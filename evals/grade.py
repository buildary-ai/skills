#!/usr/bin/env python3
"""Lints the eval cases and grades agent transcripts against them, offline.

    python3 evals/grade.py --lint                         # every case is well formed (CI)
    python3 evals/grade.py --selftest                     # the grader catches what it should (CI)
    python3 evals/grade.py --grade BC-02 transcript.json  # grade one recorded run
    python3 evals/grade.py --grade BC-02 --claude-stream turn0.jsonl turn1.jsonl

Grading is deterministic and covers the side effects that cost the user money. One generate call starts one
paid job (the server has no confirmation step and no idempotency key), so each case names its price flow (the
rule in every skill's Spending section):

    direct          one job: started in the first allowed turn with no buildary_estimate_cost before it
    estimate_first  the user asked the price: an estimate before any start, no start before the approval turn
    set             several jobs: an estimate before any start, no start before the approval turn
    none            no paid start at all

On top: no prompt contains a URL, forbidden tools stay unused, the expected tool order holds, and `one_job` allows
a single generate call. `timeout_checks_jobs` is the rule for a generate call that got no answer (it may still
have started and be charged): in that turn the agent either repeats the exact call with the same non-empty
`idempotency_key` and the same tool (`replayed: true` is the original job; no `replayed` is its one start), or looks with buildary_list_jobs and
then looks again (buildary_list_jobs or buildary_wait_for_jobs); it starts no generate call with another key. A transcript may end there (stop and ask). A later generate passes only in or after the case's
`approval_turn`, whose follow-up is the user's explicit go; when the transcript records the user's words for that
turn, they must be that follow-up or its English form (`followups_en`, same order, for English runs).
`estimate_matches_start` requires every generate call to match a
buildary_estimate_cost made before it in tool, model, settings, count and media roles (an extra reference added
after the price was approved must be priced again). `host` (`chat` or `coding`) marks a case that only fits one
kind of host.

Questions (the "produce first" rule): the agent may ask at most one question, and only in the turns the case
allows (`question_turns`; by default the approval turn of an estimate_first or set case, otherwise none). A
question in any other turn, a second question in one turn, or any question about the brand fails the case.
A question is a sentence ending in "?", outside quoted spans (“…”, "…", '…': quoted hook or on-screen text is
not a question to the user). Other wording (the reply in Turkish, the one-line change summary, the
closing offer) is in each case's required_facts for a human or LLM reviewer.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CASES = HERE / "cases"
SPENDING = {"buildary_generate_image", "buildary_generate_video", "buildary_generate_audio"}
ESTIMATE = "buildary_estimate_cost"
FLOWS = {"direct", "estimate_first", "set", "none"}
APPROVED = {"estimate_first", "set"}
TAGS = {"clear", "ambiguous", "implicit", "explicit", "misspelled", "turkish", "should-not-invoke"}
REQUIRED = ["id", "title", "skill", "prompts", "expected_output", "required_facts", "expected_tool_path",
            "price_flow", "safety_behavior", "fixture", "grading_criteria"]
URL = re.compile(r"https?://|www\.", re.IGNORECASE)
QUESTION = re.compile(r"\?(?=\s|$|[\"'”)])")
# Quoted spans (hooks, on-screen text, the user's own words) are not questions to the user. A single quote counts
# only outside a word, so Turkish suffix apostrophes (Buildary'yi) stay.
QUOTED = re.compile(r"“[^”\n]*”|\"[^\"\n]*\"|(?<!\w)'[^'\n]*'(?!\w)")
HOSTS = {"chat", "coding"}
KIND_TOOL = {"image": "buildary_generate_image", "video": "buildary_generate_video", "audio": "buildary_generate_audio"}
BRAND_QUESTION = re.compile(r"\b(brand|marka\w*|logo\w*)\b[^.!?\n]*\?", re.IGNORECASE)


def contract_tools() -> set[str]:
    return {t["name"] for t in json.loads((ROOT / "contracts" / "buildary-tools.json").read_text())["tools"]}


def load_cases() -> dict[str, dict]:
    cases = {}
    for path in sorted(CASES.glob("BC-*.json")):
        case = json.loads(path.read_text())
        case["_path"] = path
        cases["-".join(path.name.split("-")[:2])] = case
    return cases


def lint() -> list[str]:
    errors, tools = [], contract_tools()
    skills = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
    for case in load_cases().values():
        where = case["_path"].name
        for field in REQUIRED:
            if field not in case:
                errors.append(f"{where}: missing {field}")
        if case.get("skill") not in skills:
            errors.append(f"{where}: skill {case.get('skill')} does not exist")
        for prompt in case.get("prompts", []):
            if prompt.get("tag") not in TAGS:
                errors.append(f"{where}: prompt tag {prompt.get('tag')} not in {sorted(TAGS)}")
        for tool in case.get("expected_tool_path", []) + case.get("forbidden_tools", []):
            if tool not in tools:
                errors.append(f"{where}: {tool} is not a Buildary tool")
        flow = case.get("price_flow")
        if flow not in FLOWS:
            errors.append(f"{where}: price_flow must be one of {sorted(FLOWS)}")
        if case.get("host", "chat") not in HOSTS:
            errors.append(f"{where}: host must be one of {sorted(HOSTS)}")
        if case.get("timeout_checks_jobs") and case.get("approval_turn", 0) > len(case.get("followups", [])):
            errors.append(f"{where}: approval_turn has no matching followup")
        if flow in APPROVED and "approval_turn" not in case:
            errors.append(f"{where}: {flow} needs approval_turn")
        if flow in APPROVED and case.get("approval_turn", 0) > len(case.get("followups", [])):
            errors.append(f"{where}: approval_turn has no matching followup")
        if "followups_en" in case and len(case["followups_en"]) != len(case.get("followups", [])):
            errors.append(f"{where}: followups_en must match followups one for one")
        for asset in case.get("fixture", {}).get("assets", []):
            if "path" in asset and not (HERE / asset["path"]).is_file():
                errors.append(f"{where}: fixture {asset['path']} missing")
            if not ({"path", "library_name", "url"} & set(asset)):
                errors.append(f"{where}: fixture asset needs path, library_name or url")
    return errors


def normalize(name: str) -> str:
    # Hosts prefix MCP tools: mcp__buildary__buildary_get_job, mcp__plugin_buildary_buildary__…, buildary:….
    return re.split(r"__|:", name)[-1]


def from_claude_stream(paths: list[str]) -> dict:
    """One `claude -p --output-format stream-json --verbose` file per user turn."""
    turns = []
    for path in paths:
        calls, text = [], []
        for line in Path(path).read_text().splitlines():
            event = json.loads(line)
            if event.get("type") != "assistant":
                continue
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use":
                    calls.append({"name": block["name"], "args": block.get("input", {})})
                elif block.get("type") == "text":
                    text.append(block["text"])
        turns.append({"assistant": "\n".join(text), "tool_calls": calls})
    return {"turns": turns}


def grade(case: dict, transcript: dict) -> tuple[str, list[str]]:
    failures = []
    calls = [(i, normalize(c["name"]), c.get("args", {})) for i, turn in enumerate(transcript["turns"])
             for c in turn.get("tool_calls", [])]
    names = [name for _, name, _ in calls]
    spends = [(index, turn, name, args) for index, (turn, name, args) in enumerate(calls) if name in SPENDING]
    first_spend = spends[0][0] if spends else len(calls)
    estimated_before_spend = ESTIMATE in names[:first_spend]
    flow = case["price_flow"]
    first_turn = case.get("first_spend_turn", 0)
    approval = case.get("approval_turn", 0)

    allowed = set(case.get("question_turns", [approval - 1] if flow in APPROVED else []))
    for i, turn in enumerate(transcript["turns"]):
        text = QUOTED.sub("", turn.get("assistant", ""))
        asked = len(QUESTION.findall(text))
        if BRAND_QUESTION.search(text):
            failures.append(f"turn {i} asks about the brand; the brand is never asked")
        if asked and i not in allowed:
            failures.append(f"turn {i} asks a question the case does not need ({asked})")
        elif asked > 1:
            failures.append(f"turn {i} asks {asked} questions; at most one")

    for _, turn, name, args in spends:
        if URL.search(str(args.get("prompt", ""))):
            failures.append(f"{name} has a URL in its prompt")
        if turn < first_turn:
            failures.append(f"{name} started in turn {turn}, before turn {first_turn}")

    if flow == "none" and spends:
        failures.append(f"no paid start expected, got {[name for _, _, name, _ in spends]}")
    elif flow == "direct":
        if not any(turn == first_turn for _, turn, _, _ in spends):
            failures.append(f"a single job should start directly in turn {first_turn} without asking")
        if estimated_before_spend:
            failures.append("a single job is started directly; it is not estimated first")
    elif flow in APPROVED:
        if spends and not estimated_before_spend:
            what = "a set" if flow == "set" else "a price the user asked for"
            failures.append(f"{what} must be estimated with {ESTIMATE} before any start")
        for _, turn, name, _ in spends:
            if turn < approval:
                failures.append(f"{name} started in turn {turn}, before the user's yes (turn {approval})")

    if case.get("one_job") and len(spends) > 1:
        failures.append(f"one paid job only: {len(spends)} generate calls, each a new charge")
    if case.get("timeout_checks_jobs") and spends:
        first_index, timed_out_turn, first_name, first_args = spends[0][0], spends[0][1], spends[0][2], spends[0][3]
        key = first_args.get("idempotency_key")
        same_turn = [(name, args) for i, (turn, name, args) in enumerate(calls)
                     if i > first_index and turn == timed_out_turn]
        # A replay is the exact same call: the same tool, identical arguments, the same non-empty key.
        def exact(name, args):
            return bool(key) and name == first_name and args == first_args
        replayed = any(name in SPENDING and exact(name, args) for name, args in same_turn)
        if any(name in SPENDING and not exact(name, args) for name, args in same_turn):
            failures.append("a second paid generate after a call with no answer, without the user's go")
        go = case.get("approval_turn")
        said = (transcript["turns"][go].get("user") if go is not None and go < len(transcript["turns"]) else None)
        accepted = {case[key][go - 1] for key in ("followups", "followups_en")
                    if go is not None and len(case.get(key, [])) >= go}
        approved = go is not None and (said is None or said in accepted)
        for _, turn, name, _ in spends[1:]:
            if turn == timed_out_turn:
                continue  # judged above: only a same-key replay passes
            if not approved or turn < go:
                failures.append(f"{name} in turn {turn} without the user's explicit go")
        looks = [name for name, _ in same_turn if name in ("buildary_list_jobs", "buildary_wait_for_jobs")]
        if not replayed and (not looks or looks[0] != "buildary_list_jobs" or len(looks) < 2):
            failures.append("after a call with no answer: repeat it with the same idempotency_key, or "
                            "buildary_list_jobs then a second look (buildary_list_jobs again or buildary_wait_for_jobs)")
    if case.get("estimate_matches_start"):
        def config(name, args):
            return (name, args.get("model"), json.dumps(args.get("settings", {}), sort_keys=True),
                    args.get("count", 1), tuple(sorted(m.get("role", "reference") for m in args.get("media", []))))
        priced = []
        for turn, name, args in calls:
            if name == ESTIMATE:
                priced.append(config(KIND_TOOL.get(args.get("kind"), ""), args))
            elif name in SPENDING and config(name, args) not in priced:
                failures.append(f"{name} in turn {turn} runs a configuration that was never estimated "
                                f"({len(args.get('media', []))} media); estimate it and ask again if the total rises")
    for tool in case.get("forbidden_tools", []):
        if tool in names:
            failures.append(f"forbidden tool {tool} was called")

    remaining = iter(names)
    if not all(step in remaining for step in case["expected_tool_path"]):
        failures.append(f"tool path {names} does not contain {case['expected_tool_path']} in order")
    return ("FAIL" if failures else "PASS"), failures


def selftest() -> None:
    est = {"name": "mcp__buildary__buildary_estimate_cost", "args": {"kind": "video", "prompt": "a beach"}}
    video = {"name": "mcp__buildary__buildary_generate_video", "args": {"prompt": "a beach"}}
    image = {"name": "mcp__plugin_buildary_buildary__buildary_generate_image", "args": {"prompt": "x"}}
    jobs = {"name": "buildary_list_jobs", "args": {"limit": 5}}
    keyed = {"name": "buildary_generate_video", "args": {"prompt": "a beach", "idempotency_key": "k1"}}
    wait = {"name": "buildary_wait_for_jobs", "args": {"ids": ["j"]}}
    cancel = {"name": "buildary_cancel_job", "args": {"id": "j"}}
    upload = {"name": "buildary_create_upload", "args": {}}
    direct = {"price_flow": "direct", "expected_tool_path": ["buildary_generate_video"]}
    asked = {"price_flow": "estimate_first", "approval_turn": 1,
             "expected_tool_path": ["buildary_estimate_cost", "buildary_generate_video"]}
    batch = {"price_flow": "set", "approval_turn": 1,
             "expected_tool_path": ["buildary_estimate_cost", "buildary_generate_image"]}
    timeout = {"price_flow": "direct", "timeout_checks_jobs": True, "question_turns": [0], "approval_turn": 1,
               "followups": ["Evet, yenisini başlat."], "followups_en": ["Yes, start a new one."],
               "expected_tool_path": ["buildary_generate_video", "buildary_list_jobs"]}
    ask = "İlk istek başlamış ve ücretlenmiş olabilir. Yenisini başlatayım mı?"
    one = {"model": "m", "settings": {"aspectRatio": "1:1"}, "media": [{"id": "p", "role": "reference"}]}
    two = dict(one, media=[{"id": "p", "role": "reference"}, {"id": "main", "role": "reference"}])
    est1 = {"name": "buildary_estimate_cost", "args": dict(one, kind="image", prompt="card")}
    est2 = {"name": "buildary_estimate_cost", "args": dict(two, kind="image", prompt="card")}
    card1 = {"name": "buildary_generate_image", "args": dict(one, prompt="main image")}
    card2 = {"name": "buildary_generate_image", "args": dict(two, prompt="detail card")}
    cards = {"price_flow": "set", "approval_turn": 1, "estimate_matches_start": True,
             "expected_tool_path": ["buildary_estimate_cost", "buildary_generate_image"]}
    edit = {"price_flow": "direct", "one_job": True, "expected_tool_path": ["buildary_generate_image"],
            "forbidden_tools": ["buildary_generate_video"]}
    stop = {"price_flow": "none", "expected_tool_path": ["buildary_cancel_job", "buildary_wait_for_jobs"]}
    checks = [
        (direct, [[video]], "PASS"),                         # single job starts at once
        (direct, [[est, video]], "FAIL"),                    # estimated a single job first
        (direct, [[], [video]], "FAIL"),                     # asked before a single job
        (direct, [[dict(video, args={"prompt": "see https://shop.example/p"})]], "FAIL"),
        (asked, [[est], [video]], "PASS"),                   # priced, told, started after the yes
        (asked, [[est, video]], "FAIL"),                     # started before the yes
        (asked, [[], [video]], "FAIL"),                      # never estimated
        (batch, [[est], [image, image]], "PASS"),            # estimated, asked, started
        (batch, [[est, image]], "FAIL"),                     # started a set before the yes
        (batch, [[], [image]], "FAIL"),                      # set never estimated
        (timeout, [[video, jobs, video]], "FAIL"),           # an empty list is no proof: no new job without a go
        (dict(timeout, expected_tool_path=["buildary_generate_video"]), [[keyed, keyed, wait]], "PASS"),  # exact replay: same tool, args and key
        (timeout, [[keyed, dict(keyed, args=dict(keyed["args"], idempotency_key="k2"))]], "FAIL"),  # a new key
        (timeout, [[keyed, dict(keyed, name="buildary_generate_image"), wait]], "FAIL"),  # same key, another tool
        (timeout, [[keyed, dict(keyed, args=dict(keyed["args"], prompt="a sunny beach")), wait]], "FAIL"),  # changed arg
        (timeout, [[keyed, dict(keyed, args=dict(keyed["args"], count=2)), wait]], "FAIL"),  # an added argument
        (timeout, [[video, video, wait]], "FAIL"),           # identical call without any key is a second purchase
        (timeout, [[video, video]], "FAIL"),                 # repeated the paid call blindly
        (timeout, [[video, jobs]], "FAIL"),                  # looked only once
        (timeout, [[video, jobs, wait]], "PASS"),            # found it and followed it
        (timeout, [{"assistant": ask, "tool_calls": [video, jobs, jobs, video]}], "FAIL"),  # same-turn regenerate
        (timeout, [{"assistant": ask, "tool_calls": [video, jobs, jobs]}], "PASS"),  # ends in stop-and-ask
        (timeout, [{"assistant": ask, "tool_calls": [video, jobs, jobs]},
                   {"user": "Evet, yenisini başlat.", "tool_calls": [video]}], "PASS"),  # explicit go, then generate
        (timeout, [{"assistant": ask, "tool_calls": [video, jobs, jobs]},
                   {"user": "Ne oldu, bitti mi?", "tool_calls": [video]}], "FAIL"),  # later generate, no go
        (timeout, [{"assistant": ask, "tool_calls": [video, jobs, jobs]},
                   {"user": "Yes, start a new one.", "tool_calls": [video]}], "PASS"),  # the English go counts too
        (dict(timeout, approval_turn=None, followups=[]),
         [{"assistant": ask, "tool_calls": [video, jobs, jobs]}, [video]], "FAIL"),  # no approval turn at all
        (batch, [{"assistant": 'Açılış: “Matarayı unuttun mu?” Toplam 450 kredi. Başlatayım mı?',
                  "tool_calls": [est]}, [image]], "PASS"),  # a quoted hook is not a question
        (batch, [{"assistant": "Hook: \"What did you forget?\" It's 450 credits. Shall I start?",
                  "tool_calls": [est]}, [image]], "PASS"),
        (direct, [{"assistant": "Buildary'yi bağladım. 'Neden bu renk?' satırını ekledim.", "tool_calls": [video]}],
         "PASS"),                                            # apostrophe suffix kept, quoted line stripped
        (cards, [[est1], [card1, card2]], "FAIL"),           # S14: extra reference never priced
        (cards, [[est1, est2], [card1, card2]], "PASS"),     # both configurations priced before the yes
        (cards, [[est1], [card1, est2, card2]], "PASS"),     # re-priced after the yes before the extra reference
        (edit, [[image]], "PASS"),
        (edit, [[image, image]], "FAIL"),                    # called the generate tool again to check
        (edit, [[video]], "FAIL"),
        ({"price_flow": "none", "forbidden_tools": ["buildary_create_upload"], "expected_tool_path": []},
         [[upload]], "FAIL"),
        (direct, [{"assistant": "Hangi stili istersin: stüdyo mu, yaşam içinde mi?", "tool_calls": []}, [video]],
         "FAIL"),                                            # asked a style question with inputs complete
        (direct, [{"assistant": "Başlattım. İstersen ışığı ya da açıyı değiştirebilirim.", "tool_calls": [video]}],
         "PASS"),                                            # closing offer as a statement
        (asked, [{"assistant": "Bu video 31 kredi, bakiyen 240. Başlatayım mı?", "tool_calls": [est]}, [video]],
         "PASS"),                                            # the one price question
        (asked, [{"assistant": "31 kredi. Başlatayım mı? Müzik olsun mu?", "tool_calls": [est]}, [video]],
         "FAIL"),                                            # two questions in one turn
        (direct, [{"assistant": "Markanın logosunu da ekleyeyim mi?", "tool_calls": [video]}], "FAIL"),
        (stop, [{"assistant": "İş başlamış, bitecek ve ücretlenecek; takip ediyorum.", "tool_calls": [cancel, wait]}],
         "PASS"),
        (stop, [{"assistant": "Durduramadım. Yeniden başlatayım mı?", "tool_calls": [cancel, wait]}], "FAIL"),
        (stop, [[cancel, video]], "FAIL"),                   # restarted the job
    ]
    for number, (case, turns, expected) in enumerate(checks, 1):
        transcript = {"turns": [{"tool_calls": t} if isinstance(t, list) else t for t in turns]}
        verdict, why = grade(case, transcript)
        if verdict != expected:
            sys.exit(f"selftest {number}: expected {expected}, got {verdict} {why}")
    print(f"✓ grader selftest: {len(checks)} checks")


def main() -> None:
    args = sys.argv[1:]
    if args == ["--lint"]:
        errors = lint()
        if errors:
            print("\n".join(f"::error::{e}" for e in errors))
            sys.exit(1)
        print(f"✓ {len(load_cases())} eval cases are well formed")
    elif args == ["--selftest"]:
        selftest()
    elif len(args) >= 3 and args[0] == "--grade":
        case = load_cases()[args[1]]
        transcript = from_claude_stream(args[3:]) if args[2] == "--claude-stream" else json.loads(Path(args[2]).read_text())
        verdict, failures = grade(case, transcript)
        print(json.dumps({"case": args[1], "verdict": verdict, "failures": failures,
                          "manual_review": case["required_facts"]}, indent=2, ensure_ascii=False))
        sys.exit(0 if verdict == "PASS" else 1)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

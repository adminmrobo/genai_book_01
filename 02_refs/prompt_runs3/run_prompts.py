#!/usr/bin/env python3
"""교재 본문의 프롬프트를 GPT API로 실행해 결과를 out/ 에 저장한다.
쓰는 법:
  pip install openai
  (윈도우) set OPENAI_API_KEY=...   (맥·리눅스) export OPENAI_API_KEY=...
  python run_prompts.py --dry-run        # 무엇을 돌릴지 목록만 본다
  python run_prompts.py --limit 3        # 세 건만 먼저 돌려 본다
  python run_prompts.py                  # 전체
  python run_prompts.py --only p11_slogan_b,p11_slogan_c
  python run_prompts.py --runs 3 --only p02_tree_a   # 같은 프롬프트를 세 번
'manual'이 붙은 작업은 건너뛴다. context/<키>.txt 파일을 만들어 자료를 넣으면 그 작업도 돈다.
"""
import argparse, csv, datetime, json, os, sys, time
FALLBACK = ["gpt-6.2-sol", "chat-latest", "gpt-6-sol", "gpt-5.6-sol"]
def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", default="jobs.jsonl"); ap.add_argument("--out", default="out")
    ap.add_argument("--model", default=FALLBACK[0]); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--only", default="")
    ap.add_argument("--runs", type=int, default=1); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
    jobs = load(a.jobs); only = set(k for k in a.only.split(",") if k)
    os.makedirs(a.out, exist_ok=True)
    def ctx_of(j):
        f = os.path.join("context", j["key"] + ".txt")
        if os.path.exists(f): return open(f, encoding="utf-8").read().strip()
        return j.get("context", "")
    def out_path(key, r): return os.path.join(a.out, key + ("" if r == 1 else f"_run{r}") + ".md")
    todo = []
    for j in jobs:
        if only and j["key"] not in only: continue
        if "manual" in j and not os.path.exists(os.path.join("context", j["key"] + ".txt")):
            print(f"건너뜀 {j['key']}: {j['manual']}"); continue
        todo.append(j)
    if a.limit: todo = todo[:a.limit]
    print(f"돌릴 작업 {len(todo)}건 × {a.runs}번, 모델 {a.model}")
    if a.dry_run:
        for j in todo: print(" ", j["key"], "|", j["prompt"][:50].replace("\n", " "), "| 이어서:" + j["after"] if "after" in j else "")
        return
    if not os.environ.get("OPENAI_API_KEY"): sys.exit("환경 변수 OPENAI_API_KEY가 없습니다.")
    from openai import OpenAI
    client = OpenAI(); model = a.model
    logf = open(os.path.join(a.out, "log.csv"), "a", newline="", encoding="utf-8-sig"); log = csv.writer(logf)
    if logf.tell() == 0: log.writerow(["시각", "키", "번째", "모델", "상태", "입력 글자", "출력 글자", "메모"])
    def body(j):
        c = ctx_of(j); return j["prompt"] + ("\n\n" + c if c else "")
    byk = {j["key"]: j for j in jobs}
    for j in todo:
        for r in range(1, a.runs + 1):
            op = out_path(j["key"], r)
            if os.path.exists(op) and not a.force: print("이미 있음", op); continue
            msgs = []
            if "after" in j:
                prev = out_path(j["after"], 1)
                if not os.path.exists(prev): print(f"건너뜀 {j['key']}: 앞 작업 {j['after']}의 결과가 없음"); log.writerow([datetime.datetime.now().isoformat(timespec='seconds'), j["key"], r, model, "앞 결과 없음", 0, 0, ""]); break
                ans = open(prev, encoding="utf-8").read().split("\n---\n", 1)[-1].strip()
                msgs += [{"role": "user", "content": body(byk[j["after"]])}, {"role": "assistant", "content": ans}]
            msgs.append({"role": "user", "content": body(j)})
            text = None; note = ""
            for attempt in range(4):
                try:
                    resp = client.chat.completions.create(model=model, messages=msgs)
                    text = resp.choices[0].message.content or ""; break
                except Exception as e:
                    msg = str(e); note = msg[:200]
                    if "does not exist" in msg or "model_not_found" in msg:
                        nxt = [m for m in FALLBACK if m != model]
                        if FALLBACK.index(model) + 1 < len(FALLBACK) if model in FALLBACK else nxt:
                            model = FALLBACK[FALLBACK.index(model) + 1] if model in FALLBACK else nxt[0]
                            print("모델을 바꿔 다시 시도:", model); continue
                    time.sleep(3 * (attempt + 1))
            now = datetime.datetime.now().isoformat(timespec="seconds")
            if text is None:
                print("실패", j["key"], note); log.writerow([now, j["key"], r, model, "실패", len(body(j)), 0, note]); continue
            with open(op, "w", encoding="utf-8") as f:
                f.write(f"키: {j['key']}\n장: {j['chapter']}\n모델: {model}\n실행한 때: {now}\n번째: {r}\n\n[넣은 프롬프트]\n{body(j)}\n\n---\n{text}\n")
            log.writerow([now, j["key"], r, model, "완료", len(body(j)), len(text), ""]); logf.flush(); print("완료", op)
    logf.close(); print("끝. out 폴더를 통째로 zip으로 묶어 보내 주세요.")
if __name__ == "__main__": main()

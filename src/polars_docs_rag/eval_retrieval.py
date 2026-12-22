from retrieve import retrieve
from pathlib import Path
import json
from tabulate import tabulate

eval_q = Path(__file__).parents[2]/"eval"/"questions.jsonl"
read_eval_q = eval_q.read_text().split("\n")
question = []
for line in read_eval_q:
    question.append(json.loads(line))


def run_eval(question, min_score=0.4):
    result = []
    for q in question:
        collected_sources = []
        retrieved = retrieve(q["question"], min_score)
        for c_source in retrieved:
            collected_sources.append(c_source["source"])
        if q["expected_source"] is None:
            if collected_sources == []:
                hit = True
            else:
                hit = False
        elif any(x in collected_sources for x in q["expected_source"]):
            hit = True
        else:
            hit = False
        row = {
            "question": q["question"],
            "expected_source": q["expected_source"],
            "retrieved_sources": collected_sources,
            "type": q["type"],
            "hit": hit
        }
        result.append(row)
    return result

# result_re = run_eval(question, 0.5)
# print(tabulate(result_re, headers="keys", tablefmt="grid"))
# count = 0
# for res in result_re:
#     if res["hit"] == True:
#         count += 1

# print(f"hits: {count}/{len(result_re)}")
# print(f"accuracy: {count/len(result_re):.0%}")

if __name__ == "__main__":
    threshold = [0.30, 0.35, 0.40, 0.45, 0.50]
    type_w_source = ["answerable", "typo", "false_premise"]
    results = []
    for min_val in threshold:
        results_from_eval = run_eval(question, min_val)
        # print(results_from_eval)
        w_source = 0
        hits = 0
        wo_source = 0
        refusals = 0

        for res_evl in results_from_eval:
            if res_evl["type"] in type_w_source:
                w_source += 1
                if res_evl["hit"] == True:
                    hits += 1
            else:
                wo_source += 1
                if res_evl["hit"] == True:
                    refusals += 1
        
        row = {
            "threshold": min_val,
            "hit_rate@3": hits/w_source,
            "refusal_rate": refusals/wo_source
        }
        results.append(row)

    print(tabulate(results, headers="keys", tablefmt="grid"))







        
    
    
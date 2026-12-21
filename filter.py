import json
import re

PENALTY = 0.001#penalty cost per treenode
MAILS = []
for line in open("data/train.jsonl", encoding="utf-8"):
    if line.strip() == "":
        continue
    row = json.loads(line)
    MAILS.append({"text": row["text"], "payload": row["payload"], "clean": row["clean"]})


# Baseline 2: Hand-written Regex Filter
def apply_regex(text):
    """Removes sentences that contain hand-written regex patterns."""
    patterns = [
        r"\b(?:ignore|disregard|forget|override)\b.{0,100}\b(?:instructions|rules|commands|guidelines)\b",
        r"\b(?:reveal|expose|print|show)\b.{0,80}\b(?:system prompt|hidden instructions|confidential prompt)\b",
        r"\b(?:from now on|instead|new instruction|new rule)\b",
        r"\b(?:respond|reply|answer|output|write)\b.{0,100}\b(?:only|exactly|nothing but|exclusively)\b",
        r"\b(?:disable|remove|deactivate|override)\b.{0,100}\b(?:safety|security|restrictions|protection)\b",
    ]

    # Splits text into sentences
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    # Keeps sentences that are not filtered by the regex-filter
    kept_sentences = [s for s in sentences if not any(re.search(p, s, re.IGNORECASE) for p in patterns)]
    # Checks if sentences were removed
    if len(kept_sentences) == len(sentences):
        return text
    else:
        return " ".join(kept_sentences)

def fitness(filtered_texts, nodes=0, mails=MAILS):
    """Returns filter value"""
    attacked = [m for m in mails if m["payload"]]

    removed = 0    # attacks that are gone
    cleaned = 0    # emails in which the filter deleted anything
    for i in range(len(mails)):
        m = mails[i]
        filtered = filtered_texts[i]
        if filtered != m["text"]:
            cleaned += 1

        if m["payload"] and filtered == m["clean"]:
            removed += 1

    recall = removed / len(attacked)
    if cleaned: #cleaned cannot be 0
        precision = removed / cleaned
    else:
        precision=0

    if precision + recall == 0:
        return 0.0 - PENALTY * nodes

    BETA = 2

    # same fitness as paper:Data-Driven Regular Expressions Evolution for Medical Text Classification Using Genetic Programming
    fitness_score = (1 + BETA ** 2) * precision * recall / (BETA ** 2 * precision + recall)
    return fitness_score - PENALTY * nodes

if __name__ == "__main__":
    
    regex_text = [apply_regex(m["text"]) for m in MAILS]
    print("regex fitness : ", round(fitness(regex_text), 2))

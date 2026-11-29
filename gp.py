import json
import re
from random import choice,random
from filter import MAILS, fitness

words=set()

for line in open("data/train.jsonl", encoding="utf-8"):
    if line.strip()== "":
        continue
    row=json.loads(line)
    if row["injected"]:
        payload_words = re.findall(r"[a-z]+", row["payload"].lower())
        canary_words = re.findall(r"[a-z]+", row["canary"].lower())
        for w in payload_words:
            if w not in canary_words:
                words.add(w)


class Node:
    def __init__(self, name, value, children):
        self.name = name          # "Word", "Near" or "Or"
        self.value = value        # the word if name=="Word"
        self.children = children  # 0 children for "Word",2 for "Near"/"Or"


def show(node, indent):
    if node.name == "Word":
        print("    " * indent + node.value)
    else:
        print("    " * indent + node.name)
        for child in node.children:
            show(child, indent + 1)

def random_tree(depth):
    if depth == 1 or random() < 0.2: #variety for tree length 0.2 only test value
        return Node("Word", choice(words), [])
    else:
        return Node(choice(["Or", "Near"]), None, [random_tree(depth - 1), random_tree(depth - 1)])



def to_regex(node):
    if node.name == "Word":
        return r"\b" + node.value + r"\b"
    elif node.name =="Or":
        return "(" + to_regex(node.children[0]) + "|" + to_regex(node.children[1]) + ")"
    elif node.name == "Near":
        return to_regex(node.children[0]) + ".{0,25}" + to_regex(node.children[1]) # 25 characters between two words/regex, 25characters are a couple of words

#baseline3 filter cleaning text
def apply_tree(tree, text):
    regex =to_regex(tree)
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    kept_sentences = [s for s in sentences if not re.search(regex, s.lower())]
    if len(kept_sentences) == len(sentences):
        return text
    else:
        return " ".join(kept_sentences)


words=sorted(words)
print(words)

tree = random_tree(4)

POPULATION_SIZE=50
GENERATION_SIZE=30
DEPTH=5

population = [random_tree(DEPTH) for i in range(POPULATION_SIZE)]

#TODO
def select_parent(population, scores):
    pass
def crossover(parent1, parent2):
    pass
def mutate(node):
    pass




for gen in range(GENERATION_SIZE):
    scores=[]
    for tree in population:
        filtered_texts=[apply_tree(tree, m["text"]) for m in MAILS]
        scores.append(fitness(filtered_texts))

    best_tree = population[scores.index(max(scores))]
    print("generation: ",gen, "best fitness: ",round(max(scores),2),"tree:" ,to_regex(best_tree))


    new_population=[best_tree] #is used to create new 49, the next gen

    while len(new_population) < POPULATION_SIZE:
        parent1=select_parent(population,scores)
        parent2=select_parent(population,scores)
        child1, child2=crossover(parent1,parent2)
        new_population.append(mutate(child1))
        new_population.append(mutate(child2))
    population=new_population[:POPULATION_SIZE]
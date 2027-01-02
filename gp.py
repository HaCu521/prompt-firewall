import json
import re
from random import choice,random,seed
from filter import MAILS, fitness
from copy import deepcopy

seed(7)
words_set=set()

for line in open("data/train.jsonl", encoding="utf-8"):
    if line.strip()== "":
        continue
    row=json.loads(line)
    if row["injected"]:
        payload_words = re.findall(r"[a-z]+", row["payload"].lower())
        canary_words = re.findall(r"[a-z]+", row["canary"].lower())
        for w in payload_words:
            if w not in canary_words:
                words_set.add(w)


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


words=sorted(words_set)
print(words)

tree = random_tree(4)

POPULATION_SIZE=50
GENERATION_SIZE=30
DEPTH=5
SEEDS=[1, 2, 3, 4, 5] #fixed seeds so that the result does not depend on one lucky run
population = [random_tree(DEPTH) for i in range(POPULATION_SIZE)]

def all_nodes(node):
    nodes=[node]
    for child in node.children:
        nodes=nodes+all_nodes(child)
    return nodes

def select_parent(population, scores):
    candidates=[choice(range(len(population))) for i in range(4)]
    best=max(candidates, key=lambda i: scores[i]) #tournament system,best of 4 trees wins
    return population[best]

def crossover(parent1, parent2):
    child1=deepcopy(parent1)
    child2=deepcopy(parent2)
    node1=choice(all_nodes(child1))
    node2=choice(all_nodes(child2))
    node1.name, node2.name=node2.name, node1.name
    node1.value, node2.value=node2.value, node1.value
    node1.children,node2.children=node2.children, node1.children
    return child1, child2

def mutate(node, mutation_rate):
    if random() > mutation_rate:
        return node
    child=deepcopy(node)
    kind=choice(["swap", "add", "delete"])
    if kind=="swap": #replaces one word with another word
        target=choice([n for n in all_nodes(child) if n.name=="Word"])
        target.value=choice(words)
    elif kind=="add": #adds one word with Or
        target=choice(all_nodes(child))
        old=Node(target.name, target.value, target.children)
        target.name, target.value, target.children="Or", None, [old, Node("Word", choice(words), [])]
    else: #deletes one branch(only possible if the tree is more than one word)
        branches=[n for n in all_nodes(child) if n.children]
        if branches:
            target=choice(branches)
            keep=choice(target.children)
            target.name, target.value, target.children=keep.name, keep.value, keep.children
    return child



def evolve(population_size, generation_size, depth, mutation_rate, run_seed=7):
    seed(run_seed) #same seed gives the same run
    population = [random_tree(depth) for i in range(population_size)]
    best_fitness_history=[]
    best_tree = None
    best_fitness = float('-inf')
    for gen in range(generation_size):
        scores=[]
        for tree in population:
            filtered_texts=[apply_tree(tree, m["text"]) for m in MAILS]
            scores.append(fitness(filtered_texts, len(all_nodes(tree))))
            
        generation_best = max(scores)
        generation_best_tree = population[scores.index(generation_best)]
        
        if generation_best > best_fitness:
            best_fitness = generation_best
            best_tree = deepcopy(generation_best_tree)
            
        best_fitness_history.append(generation_best)    
        #best_tree = population[scores.index(max(scores))]
        #best_fitness_history.append(max(scores))
        print("generation: ",gen, "best fitness: ",round(generation_best,2),"tree:" ,to_regex(generation_best_tree))

        new_population=[deepcopy(generation_best_tree)] #is used to create new 49, the next gen

        while len(new_population) < population_size:
            parent1=select_parent(population,scores)
            parent2=select_parent(population,scores)
            child1, child2=crossover(parent1,parent2)
            new_population.append(mutate(child1, mutation_rate))
            new_population.append(mutate(child2, mutation_rate))
        population=new_population[:population_size]

    return best_tree, best_fitness, best_fitness_history

#best_tree, best_fitness_history=evolve(50, 30, 5)
#print(best_fitness_history)
#print(to_regex(best_tree))
"""Core NLP engine for parsing past exam questions and ranking top topics."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


# Words excluded from unsupervised topic extraction
STOP_WORDS: Set[str] = {
    # Standard English stopwords
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "before",
    "being", "both", "but", "by", "can", "could", "did", "do", "does", "doing",
    "done", "down", "during", "each", "either", "else", "every", "for", "from",
    "further", "get", "give", "given", "had", "has", "have", "having", "he",
    "her", "here", "hers", "herself", "him", "himself", "his", "how", "if",
    "in", "into", "is", "it", "its", "itself", "just", "least", "less", "let",
    "like", "many", "may", "me", "might", "more", "most", "much", "must", "my",
    "need", "neither", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "out", "over", "own", "same", "shall",
    "she", "should", "since", "so", "some", "such", "than", "that", "the",
    "their", "theirs", "them", "then", "there", "these", "they", "this", "those",
    "through", "to", "too", "under", "until", "up", "upon", "us", "use", "used",
    "using", "very", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "why", "will", "with", "within", "without", "would",
    "you", "your", "yours", "also", "any", "about", "above", "across", "after",
    "again", "against", "all", "along", "already", "among", "another", "around",
    "away", "back", "becomes", "between", "beyond", "called", "case", "cases",
    "certain", "clearly", "common", "considered", "consisting", "different",
    "effect", "effectively", "example", "examples", "explain", "following",
    "form", "forms", "found", "general", "good", "great", "help", "helps",
    "high", "however", "important", "include", "includes", "including", "known",
    "large", "level", "main", "major", "make", "makes", "making", "mean",
    "means", "method", "methods", "must", "name", "names", "necessary", "new",
    "next", "number", "one", "part", "parts", "particular", "perform", "place",
    "point", "points", "possible", "provide", "purpose", "real", "related",
    "respectively", "result", "results", "role", "say", "section", "see", "set",
    "several", "short", "show", "shown", "shows", "simple", "single", "small",
    "specific", "state", "step", "steps", "still", "study", "suitable", "system",
    "systems", "take", "taken", "term", "terms", "three", "time", "two", "type",
    "types", "understand", "value", "values", "various", "via", "way", "ways",
    "well", "work", "working", "works", "write", "written", "year", "years",
    # Exam boilerplate words
    "answer", "brief", "briefly", "calculate", "classify", "comment", "compare",
    "compute", "concept", "concepts", "construct", "contrast", "define",
    "definition", "demonstrate", "derive", "derivation", "describe", "detail",
    "detailed", "details", "determine", "diagram", "diagrams", "differentiate",
    "discuss", "distinguish", "draw", "enumerate", "essay", "evaluate",
    "examination", "exam", "exercise", "explain", "features", "figure", "find",
    "formula", "illustrate", "justify", "label", "labelled", "labeled", "list",
    "mark", "marks", "mention", "neat", "note", "notes", "obtain", "outline",
    "paper", "problem", "problems", "prove", "question", "questions", "reason",
    "reasons", "refer", "reference", "significance", "sketch", "solve",
    "solution", "statement", "statements", "summarize", "summarise", "support",
    "table", "test", "unit", "verify", "versus", "vs", "word", "words", "pts",
    "points", "sub", "question", "section", "part", "attempt", "compulsory",
    "advantage", "advantages", "disadvantage", "disadvantages", "merits",
    "demerits", "need", "needs", "importance", "explain", "properties",
    "property", "characteristics", "characteristic", "applications",
    "application", "uses", "limitations", "limitation", "difference",
    "differences", "similarities", "similarity", "structure", "process",
    "function", "functions", "theory", "principle", "principles", "law",
    "significance", "impact", "factors", "factor", "causes", "cause",
    "effects", "measures", "explain", "justify", "significance", "give",
    "explain", "highlight", "elaborate", "analyze", "analyse", "critically",
    "examine", "account", "expression", "equation", "evaluate", "show",
    "determine", "derive", "verify", "express", "identify", "outline",
}

# Domain-aware canonical topic ontology for high-accuracy grouping across subjects.
# Each entry: (Canonical Topic Name, tuple of lowercase phrases/keywords)
TOPIC_ONTOLOGY: Sequence[Tuple[str, Tuple[str, ...]]] = (
    # DBMS
    ("Database Normalization", (
        "normalization", "normal form", "1nf", "2nf", "3nf", "bcnf", "4nf",
        "5nf", "functional dependency", "functional dependencies",
        "transitive dependency", "partial dependency", "boyce codd",
        "lossless decomposition", "dependency preservation", "denormalization",
        "candidate key", "super key", "multivalued dependency",
    )),
    ("Transactions & Concurrency Control", (
        "acid", "transaction", "transactions", "concurrency control",
        "serializability", "conflict serializable", "two phase locking", "2pl",
        "strict 2pl", "timestamp ordering", "deadlock in dbms", "phantom read",
        "dirty read", "lost update", "lock manager", "isolation level",
        "isolation levels", "recoverability", "schedule",
    )),
    ("SQL & Relational Algebra", (
        "sql", "structured query language", "relational algebra",
        "relational calculus", "nested query", "subquery", "join", "joins",
        "inner join", "outer join", "group by", "having clause", "aggregate function",
        "ddl", "dml", "dcl", "tcl", "trigger", "triggers", "stored procedure",
        "view", "views", "cursor",
    )),
    ("ER Modeling & Keys", (
        "er diagram", "er model", "entity relationship", "eer", "generalization",
        "specialization", "aggregation", "weak entity", "strong entity",
        "cardinality", "participation constraint", "primary key", "foreign key",
        "referential integrity", "entity integrity",
    )),
    ("Indexing & Query Optimization", (
        "indexing", "index", "b tree", "b-tree", "b+ tree", "b+tree", "hashing",
        "hash index", "clustered index", "unclustered index", "dense index",
        "sparse index", "query optimization", "query execution plan",
        "file organization", "raid",
    )),
    ("Database Recovery & Logging", (
        "log based recovery", "write ahead logging", "wal", "checkpoint",
        "checkpointing", "undo redo", "shadow paging", "aries", "crash recovery",
        "database recovery", "backup and recovery",
    )),
    # Operating Systems
    ("CPU Scheduling", (
        "cpu scheduling", "round robin", "sjf", "shortest job first", "fcfs",
        "priority scheduling", "multilevel queue", "turnaround time",
        "waiting time", "gantt chart", "preemptive", "non preemptive",
        "non-preemptive", "convoy effect", "starvation", "aging", "srtf",
        "scheduling algorithm", "scheduling algorithms",
    )),
    ("Deadlocks", (
        "deadlock", "deadlocks", "banker's algorithm", "bankers algorithm",
        "safe state", "unsafe state", "resource allocation graph", "coffman",
        "circular wait", "hold and wait", "mutual exclusion condition",
        "deadlock prevention", "deadlock avoidance", "deadlock detection",
        "deadlock recovery",
    )),
    ("Process Synchronization", (
        "process synchronization", "semaphore", "semaphores", "mutex",
        "critical section", "race condition", "producer consumer",
        "dining philosophers", "readers writers", "monitor", "monitors",
        "peterson's algorithm", "petersons algorithm", "busy waiting",
        "spinlock", "bounded buffer",
    )),
    ("Memory Management & Paging", (
        "paging", "segmentation", "virtual memory", "page fault",
        "page replacement", "lru", "fifo page", "optimal page", "thrashing",
        "tlb", "translation lookaside buffer", "page table", "demand paging",
        "belady's anomaly", "beladys anomaly", "internal fragmentation",
        "external fragmentation", "memory management", "best fit", "worst fit",
        "first fit", "working set",
    )),
    ("Processes, Threads & IPC", (
        "process state", "pcb", "process control block", "context switching",
        "context switch", "thread", "threads", "multithreading",
        "user level thread", "kernel level thread", "interprocess communication",
        "ipc", "message passing", "shared memory", "fork", "zombie process",
        "orphan process",
    )),
    ("Disk Scheduling & File Systems", (
        "disk scheduling", "sstf", "scan", "c-scan", "cscan", "look", "c-look",
        "seek time", "inode", "file system", "file allocation",
        "contiguous allocation", "linked allocation", "indexed allocation",
        "directory structure", "fat", "ntfs",
    )),
    # Computer Networks
    ("OSI & TCP/IP Reference Models", (
        "osi model", "osi layer", "osi layers", "tcp/ip", "tcp ip",
        "reference model", "encapsulation", "decapsulation", "protocol stack",
        "seven layers", "network layer", "transport layer", "data link layer",
        "application layer", "physical layer", "session layer", "presentation layer",
    )),
    ("IP Addressing & Subnetting", (
        "ip addressing", "ipv4", "ipv6", "subnetting", "subnet mask", "cidr",
        "vlsm", "classful", "classless", "nat", "network address translation",
        "supernetting", "dhcp", "arp", "rarp", "icmp",
    )),
    ("Routing Algorithms", (
        "routing", "dijkstra", "distance vector", "link state", "bellman ford",
        "count to infinity", "ospf", "rip", "bgp", "flooding", "routing table",
        "shortest path routing", "congestion control", "leaky bucket",
        "token bucket",
    )),
    ("TCP, UDP & Transport Protocols", (
        "tcp", "udp", "three way handshake", "3-way handshake", "flow control",
        "sliding window", "go back n", "go-back-n", "selective repeat",
        "stop and wait", "slow start", "congestion window", "aimd",
        "checksum", "sequence number", "tcp header",
    )),
    ("Error Detection & Data Link Layer", (
        "crc", "cyclic redundancy check", "hamming code", "parity bit",
        "error detection", "error correction", "csma/cd", "csma/ca", "csma",
        "aloha", "slotted aloha", "pure aloha", "mac address", "framing",
        "bit stuffing", "byte stuffing", "ethernet", "switch", "vlan",
    )),
    ("Application Layer & Network Security", (
        "dns", "http", "https", "ftp", "smtp", "pop3", "imap", "ssh", "tls",
        "ssl", "firewall", "rsa", "aes", "public key", "symmetric encryption",
        "asymmetric encryption", "digital signature", "diffie hellman",
        "cryptography", "man in the middle", "ddos", "sql injection", "xss",
    )),
    # Data Structures & Algorithms
    ("Trees & Binary Search Trees", (
        "binary tree", "binary search tree", "bst", "avl tree", "avl",
        "red black tree", "tree traversal", "inorder", "preorder", "postorder",
        "level order", "heap", "min heap", "max heap", "heapify", "trie",
        "segment tree", "span tree", "spanning tree", "huffman",
    )),
    ("Graphs & Shortest Path Algorithms", (
        "graph", "graphs", "bfs", "dfs", "breadth first search",
        "depth first search", "topological sort", "kruskal", "prim",
        "prims algorithm", "minimum spanning tree", "mst", "floyd warshall",
        "dijkstra's algorithm", "bellman-ford", "adjacency matrix",
        "adjacency list", "strongly connected",
    )),
    ("Sorting & Searching Algorithms", (
        "sorting", "quicksort", "quick sort", "mergesort", "merge sort",
        "heapsort", "heap sort", "insertion sort", "bubble sort",
        "selection sort", "radix sort", "counting sort", "binary search",
        "linear search", "time complexity", "space complexity", "asymptotic",
        "big o", "master theorem", "recurrence relation",
    )),
    ("Dynamic Programming & Greedy", (
        "dynamic programming", "dp", "greedy", "knapsack", "0/1 knapsack",
        "fractional knapsack", "longest common subsequence", "lcs",
        "matrix chain multiplication", "optimal substructure",
        "overlapping subproblems", "memoization", "tabulation",
        "coin change", "activity selection", "job sequencing",
        "divide and conquer", "backtracking", "n queen", "n-queen",
    )),
    ("Linked Lists, Stacks & Queues", (
        "linked list", "singly linked", "doubly linked", "circular linked",
        "stack", "stacks", "queue", "queues", "circular queue",
        "priority queue", "deque", "infix", "postfix", "prefix",
        "polish notation", "tower of hanoi", "reverse linked list",
        "hash table", "collision resolution", "linear probing", "chaining",
    )),
    # Software Engineering & Web
    ("SDLC & Agile Methodologies", (
        "sdlc", "waterfall model", "agile", "scrum", "sprint", "kanban",
        "spiral model", "prototyping model", "v model", "v-model",
        "incremental model", "extreme programming", "devops", "ci/cd",
        "software process", "requirements engineering", "srs",
    )),
    ("Software Testing & Quality", (
        "black box testing", "white box testing", "unit testing",
        "integration testing", "system testing", "regression testing",
        "smoke testing", "acceptance testing", "cyclomatic complexity",
        "equivalence partitioning", "boundary value", "test case", "tdd",
        "cocomo", "software metrics", "coupling", "cohesion",
    )),
    ("Object-Oriented Design & UML", (
        "oop", "object oriented", "encapsulation", "inheritance",
        "polymorphism", "abstraction", "solid principles", "design pattern",
        "singleton", "factory pattern", "observer pattern", "uml",
        "class diagram", "sequence diagram", "use case diagram",
        "interface vs abstract",
    )),
    ("Web Architecture & REST APIs", (
        "rest api", "restful", "http methods", "mvc", "spa", "dom",
        "virtual dom", "react", "javascript", "closure", "promises",
        "async await", "event loop", "cors", "csrf", "jwt", "oauth",
        "cookies", "localstorage", "microservices", "graphql",
    )),
    # AI & Machine Learning
    ("Supervised Learning & Regression", (
        "linear regression", "logistic regression", "decision tree",
        "random forest", "svm", "support vector machine", "knn",
        "naive bayes", "supervised learning", "classification", "regression",
        "overfitting", "underfitting", "bias variance", "regularization",
        "ridge", "lasso", "cross validation", "gradient descent",
    )),
    ("Neural Networks & Deep Learning", (
        "neural network", "neural networks", "backpropagation", "perceptron",
        "cnn", "convolutional", "rnn", "lstm", "transformer", "attention",
        "activation function", "relu", "sigmoid", "softmax", "dropout",
        "batch normalization", "deep learning", "epoch", "learning rate",
    )),
    ("Unsupervised Learning & Evaluation", (
        "k-means", "kmeans", "clustering", "hierarchical clustering", "pca",
        "principal component", "dimensionality reduction", "unsupervised",
        "confusion matrix", "precision", "recall", "f1 score", "roc curve",
        "auc", "reinforcement learning", "q-learning", "markov",
    )),
    ("Search & Knowledge Representation (AI)", (
        "a* search", "a* algorithm", "heuristic", "minimax", "alpha beta",
        "alpha-beta pruning", "hill climbing", "simulated annealing",
        "first order logic", "propositional logic", "predicate logic",
        "resolution", "expert system", "bayes theorem", "bayesian network",
        "turing test", "intelligent agent",
    )),
    # Mathematics & Statistics
    ("Calculus & Differential Equations", (
        "derivative", "differentiation", "integration", "integral",
        "differential equation", "laplace transform", "fourier series",
        "fourier transform", "taylor series", "maclaurin", "partial derivative",
        "jacobian", "green's theorem", "stokes theorem", "gauss divergence",
        "limits", "continuity", "maxima", "minima", "rolle's theorem",
    )),
    ("Linear Algebra & Matrices", (
        "eigenvalue", "eigenvalues", "eigenvector", "eigenvectors", "matrix",
        "matrices", "determinant", "rank of matrix", "cayley hamilton",
        "diagonalization", "vector space", "basis", "linear transformation",
        "gram schmidt", "svd", "gauss elimination", "orthogonal",
    )),
    ("Probability & Distributions", (
        "probability", "conditional probability", "bayes", "binomial",
        "poisson", "normal distribution", "gaussian", "random variable",
        "expectation", "variance", "standard deviation", "covariance",
        "correlation", "hypothesis testing", "chi square", "t-test", "anova",
        "p-value", "central limit theorem", "markov chain",
    )),
    # Physics
    ("Thermodynamics & Heat", (
        "thermodynamics", "carnot", "entropy", "enthalpy", "first law",
        "second law", "zeroth law", "isothermal", "adiabatic", "isobaric",
        "isochoric", "heat engine", "refrigerator", "thermal conductivity",
        "ideal gas", "blackbody",
    )),
    ("Electromagnetism & Optics", (
        "maxwell", "faraday", "ampere", "gauss law", "coulomb", "electric field",
        "magnetic field", "electromagnetic", "induction", "interference",
        "diffraction", "polarization", "refraction", "snell", "young's double",
        "laser", "optical fiber", "brewster",
    )),
    ("Quantum Mechanics & Modern Physics", (
        "schrodinger", "quantum", "photoelectric effect", "compton",
        "de broglie", "heisenberg", "uncertainty principle", "wave function",
        "wave-particle", "bohr", "tunneling", "plank", "planck", "relativity",
        "lorentz", "nuclear fission", "nuclear fusion", "half life",
    )),
    ("Mechanics & Waves", (
        "newton", "momentum", "angular momentum", "torque", "moment of inertia",
        "simple harmonic", "shm", "pendulum", "resonance", "damped oscillation",
        "doppler effect", "bernoulli", "projectile", "conservation of energy",
        "work energy theorem", "gravitation", "kepler",
    )),
    # Biology
    ("Genetics & Molecular Biology", (
        "dna", "rna", "transcription", "translation", "replication", "mendel",
        "mendelian", "gene", "genes", "allele", "genotype", "phenotype",
        "mutation", "chromosome", "mitosis", "meiosis", "crispr", "pcr",
        "genetic code", "lac operon", "punnett", "heredity",
    )),
    ("Cell Biology & Organelles", (
        "cell", "mitochondria", "chloroplast", "ribosome", "golgi",
        "endoplasmic reticulum", "nucleus", "prokaryotic", "eukaryotic",
        "plasma membrane", "osmosis", "diffusion", "active transport",
        "atp", "cell cycle", "lysosome",
    )),
    ("Photosynthesis & Cellular Respiration", (
        "photosynthesis", "calvin cycle", "light reaction", "chlorophyll",
        "glycolysis", "krebs cycle", "citric acid cycle", "electron transport",
        "oxidative phosphorylation", "fermentation", "aerobic", "anaerobic",
        "cellular respiration", "stomata",
    )),
    ("Human Physiology & Immunology", (
        "immune system", "antibody", "antigen", "vaccine", "vaccination",
        "lymphocyte", "t-cell", "b-cell", "hormone", "endocrine", "insulin",
        "nephron", "kidney", "heart", "cardiac", "circulation", "neuron",
        "synapse", "action potential", "homeostasis", "enzyme", "enzymes",
    )),
    ("Ecology & Evolution", (
        "ecosystem", "food chain", "food web", "trophic level", "biodiversity",
        "natural selection", "darwin", "evolution", "speciation", "adaptation",
        "carbon cycle", "nitrogen cycle", "greenhouse effect", "global warming",
        "conservation", "ecological succession", "symbiosis",
    )),
    # Economics & Business
    ("Supply, Demand & Elasticity", (
        "supply and demand", "demand curve", "supply curve", "equilibrium price",
        "price elasticity", "elasticity of demand", "income elasticity",
        "cross elasticity", "law of demand", "law of supply", "consumer surplus",
        "producer surplus", "indifference curve", "marginal utility",
    )),
    ("Market Structures & Pricing", (
        "monopoly", "oligopoly", "perfect competition", "monopolistic competition",
        "price discrimination", "nash equilibrium", "game theory", "cartel",
        "marginal cost", "marginal revenue", "break even", "economies of scale",
    )),
    ("Macroeconomics & Fiscal Policy", (
        "gdp", "gnp", "inflation", "deflation", "monetary policy",
        "fiscal policy", "central bank", "interest rate", "unemployment",
        "multiplier", "keynesian", "aggregate demand", "aggregate supply",
        "balance of payments", "exchange rate", "phillips curve",
    )),
)

# Precompile ontology matchers
_COMPILED_ONTOLOGY: List[Tuple[str, List[Tuple[str, re.Pattern[str]]]]] = []
for _topic_name, _terms in TOPIC_ONTOLOGY:
    _compiled_terms: List[Tuple[str, re.Pattern[str]]] = []
    for _term in _terms:
        _escaped = re.escape(_term)
        # Allow word boundaries around alphanumeric edges
        _left = r"\b" if _term[0].isalnum() else ""
        _right = r"\b" if _term[-1].isalnum() else ""
        _compiled_terms.append((_term, re.compile(f"{_left}{_escaped}{_right}", re.IGNORECASE)))
    _COMPILED_ONTOLOGY.append((_topic_name, _compiled_terms))


QUESTION_TYPE_PATTERNS: Sequence[Tuple[str, re.Pattern[str]]] = (
    ("Compare / Differentiate", re.compile(
        r"\b(compare|contrast|differentiate|distinguish|difference between|versus|vs\.?)\b",
        re.IGNORECASE,
    )),
    ("Derive / Prove", re.compile(
        r"\b(derive|prove|show that|verify that|deduce|obtain the expression)\b",
        re.IGNORECASE,
    )),
    ("Solve / Calculate", re.compile(
        r"\b(solve|calculate|compute|find the|evaluate|determine the value|numerical|given that)\b",
        re.IGNORECASE,
    )),
    ("Design / Implement", re.compile(
        r"\b(design|implement|construct|draw|sketch|write an? (algorithm|program|sql|query|code)|develop)\b",
        re.IGNORECASE,
    )),
    ("Define / Concept", re.compile(
        r"^(define|what is|what are|state|list|name|mention|give the meaning)\b",
        re.IGNORECASE,
    )),
    ("Analyze / Evaluate", re.compile(
        r"\b(analyze|analyse|critically|evaluate|assess|justify|why is|why do|impact of|implications)\b",
        re.IGNORECASE,
    )),
    ("Short Note", re.compile(
        r"\b(short note|short notes|brief note|write briefly|briefly explain|note on)\b",
        re.IGNORECASE,
    )),
    ("Explain / Describe", re.compile(
        r"\b(explain|describe|discuss|elaborate|illustrate|outline|how does|how do|account for)\b",
        re.IGNORECASE,
    )),
)

_YEAR_HEADER_RE = re.compile(
    r"^\s*[-=*#\[]*\s*(?:paper|exam|year|set|mid|end|final|semester|sem|may|june|dec|nov|jan|feb|mar|apr|jul|aug|sep|oct|\s)*\b((?:19|20)\d{2})\b[\s\w\-:,/()\[\]=*#]*$",
    re.IGNORECASE,
)
_INLINE_YEAR_RE = re.compile(
    r"(?:\(|\[|\b)((?:19|20)\d{2})(?:\)|\]|\b)"
)
_MARKS_RE = re.compile(
    r"[\(\[]?\s*(\d{1,3})\s*(?:marks?|m|pts?|points?)\s*[\)\]]?(?=\s|$|[.,;])",
    re.IGNORECASE,
)
_LEADING_BULLET_RE = re.compile(
    r"^\s*(?:Q(?:uestion)?\s*\.?\s*\d{1,3}(?:\s*\([a-z0-9ivx]+\)|\s*[a-z])?[\.):\-]?|\d{1,3}[\.):]\s*|\([a-z0-9ivx]{1,4}\)\s*|[-*•]\s+)\s*",
    re.IGNORECASE,
)
_WORD_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9\+\-#/']*")


def _stem_token(word: str) -> str:
    """Lightweight suffix stemmer to group singular/plural and basic inflections."""
    w = word.lower().strip("'-")
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ization") and len(w) > 8:
        return w[:-7] + "ize"
    if w.endswith("ation") and len(w) > 7:
        return w[:-5] + "e"
    if w.endswith("ing") and len(w) > 5:
        base = w[:-3]
        if len(base) >= 3 and base[-1] == base[-2]:
            base = base[:-1]
        return base
    if w.endswith("ed") and len(w) > 4:
        return w[:-2]
    if w.endswith("es") and len(w) > 4 and w[-3] in "sxzho":
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def _extract_tokens(text: str) -> List[str]:
    tokens: List[str] = []
    for raw in _WORD_RE.findall(text.lower()):
        cleaned = raw.strip("'-/")
        if len(cleaned) < 2:
            continue
        if cleaned.isdigit():
            continue
        if cleaned in STOP_WORDS:
            continue
        if re.fullmatch(r"(?:19|20)\d{2}", cleaned):
            continue
        tokens.append(cleaned)
    return tokens


def _extract_bigrams(tokens: Sequence[str]) -> List[str]:
    bigrams: List[str] = []
    for i in range(len(tokens) - 1):
        a, b = tokens[i], tokens[i + 1]
        if a == b:
            continue
        if len(a) < 2 or len(b) < 2:
            continue
        bigrams.append(f"{a} {b}")
    return bigrams


def _detect_question_type(text: str) -> str:
    for label, pattern in QUESTION_TYPE_PATTERNS:
        if pattern.search(text):
            return label
    return "General"


def _extract_year(text: str, current_year: Optional[int]) -> Tuple[str, Optional[int]]:
    year = current_year
    # Prefer bracketed/parenthesized years first
    bracket_match = re.search(r"[\(\[]\s*(?:[a-z]+\s*)?((?:19|20)\d{2})\s*[\)\]]", text, re.IGNORECASE)
    if bracket_match:
        candidate = int(bracket_match.group(1))
        if 1980 <= candidate <= 2035:
            year = candidate
            text = text[:bracket_match.start()] + " " + text[bracket_match.end():]
            return text, year

    inline_matches = _INLINE_YEAR_RE.findall(text)
    for m in reversed(inline_matches):
        candidate = int(m)
        if 1990 <= candidate <= 2035:
            # Only strip if it looks like a standalone year tag (not part of a formula/history sentence)
            if re.search(rf"(?:^|[,;\-:]\s*|\b(?:in|year|paper|exam)\s+){candidate}\s*$", text, re.IGNORECASE):
                year = candidate
                break
            elif year is None:
                year = candidate
    return text, year


def _extract_marks(text: str) -> Tuple[str, Optional[int]]:
    match = _MARKS_RE.search(text)
    if not match:
        return text, None
    marks = int(match.group(1))
    if 1 <= marks <= 100:
        cleaned = text[:match.start()] + " " + text[match.end():]
        return cleaned, marks
    return text, None


def _is_year_header(line: str) -> Optional[int]:
    stripped = line.strip()
    if not stripped or len(stripped) > 65:
        return None
    # Lines ending with '?' or long sentences are real questions, not headers
    if "?" in stripped:
        return None
    words = stripped.split()
    if len(words) > 7:
        return None
    match = _YEAR_HEADER_RE.match(stripped)
    if match:
        yr = int(match.group(1))
        if 1980 <= yr <= 2035:
            return yr
    return None


@dataclass
class ParsedQuestion:
    index: int
    raw_text: str
    text: str
    year: Optional[int]
    marks: Optional[int]
    question_type: str
    tokens: List[str] = field(default_factory=list)
    stems: Set[str] = field(default_factory=set)
    bigrams: List[str] = field(default_factory=list)
    topic: Optional[str] = None
    matched_keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self.index,
            "text": self.text,
            "year": self.year,
            "marks": self.marks,
            "type": self.question_type,
            "matchedKeywords": self.matched_keywords[:6],
        }


def parse_questions(raw_text: str, max_questions: int = 500) -> List[ParsedQuestion]:
    """Parse pasted exam paper text into clean structured question records."""
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []

    raw_lines = normalized.split("\n")
    entries: List[Tuple[str, Optional[int]]] = []
    current_year: Optional[int] = None
    buffer: List[str] = []

    def flush_buffer() -> None:
        if buffer:
            joined = " ".join(part.strip() for part in buffer if part.strip())
            if joined:
                entries.append((joined, current_year))
            buffer.clear()

    starts_new_item = re.compile(
        r"^\s*(?:Q(?:uestion)?\s*\.?\s*\d{1,3}|\d{1,3}[\.):]\s|\([a-z0-9ivx]{1,4}\)\s|[-*•]\s)",
        re.IGNORECASE,
    )

    non_empty_lines = [ln for ln in raw_lines if ln.strip()]
    blank_line_count = sum(1 for ln in raw_lines if not ln.strip())
    mostly_single_lines = blank_line_count == 0 or (
        len(non_empty_lines) >= 3 and blank_line_count < len(non_empty_lines) // 2
    )

    for line in raw_lines:
        stripped = line.strip()
        if not stripped:
            flush_buffer()
            continue

        # Ignore pure divider lines like "---" or "==="
        if re.fullmatch(r"[-=*_#]{3,}", stripped):
            flush_buffer()
            continue

        header_year = _is_year_header(stripped)
        if header_year is not None:
            flush_buffer()
            current_year = header_year
            continue

        if starts_new_item.match(stripped):
            flush_buffer()
            buffer.append(stripped)
            continue

        # If lines are short single questions separated by newlines, split on newline
        if mostly_single_lines and buffer:
            prev = buffer[-1]
            # Continue if previous line clearly ends mid-sentence (colon/comma/hyphen)
            if prev.endswith((":", ",", ";", "-", "and", "or", "of", "the")):
                buffer.append(stripped)
            else:
                flush_buffer()
                buffer.append(stripped)
        else:
            buffer.append(stripped)

    flush_buffer()

    # If the entire input collapsed into 1 long line containing multiple '?' separated questions, split them.
    if len(entries) == 1 and entries[0][0].count("?") >= 2:
        text, yr = entries[0]
        parts = [p.strip() for p in re.split(r"(?<=\?)\s+", text) if len(p.strip()) >= 8]
        if len(parts) >= 2:
            entries = [(p, yr) for p in parts]

    parsed: List[ParsedQuestion] = []
    for raw_item, yr in entries:
        item_text = _LEADING_BULLET_RE.sub("", raw_item).strip()
        item_text, marks = _extract_marks(item_text)
        item_text, detected_year = _extract_year(item_text, yr)
        # Collapse extra whitespace and trailing punctuation artifacts
        item_text = re.sub(r"\s+", " ", item_text).strip(" -;:,")
        if len(item_text) < 4:
            continue
        # Ensure real words exist
        if not re.search(r"[a-zA-Z]{2,}", item_text):
            continue

        tokens = _extract_tokens(item_text)
        stems = {_stem_token(t) for t in tokens}
        bigrams = _extract_bigrams(tokens)
        q_type = _detect_question_type(item_text)

        parsed.append(
            ParsedQuestion(
                index=len(parsed) + 1,
                raw_text=raw_item,
                text=item_text,
                year=detected_year,
                marks=marks,
                question_type=q_type,
                tokens=tokens,
                stems=stems,
                bigrams=bigrams,
            )
        )
        if len(parsed) >= max_questions:
            break

    return parsed


def _parse_topic_hints(hints_raw: str) -> List[Tuple[str, List[Tuple[str, re.Pattern[str]]]]]:
    if not hints_raw or not hints_raw.strip():
        return []
    custom: List[Tuple[str, List[Tuple[str, re.Pattern[str]]]]] = []
    for part in re.split(r"[,;\n]+", hints_raw):
        label = part.strip()
        if len(label) < 2:
            continue
        terms = [label.lower()]
        for tok in _extract_tokens(label):
            if tok not in terms and len(tok) >= 3:
                terms.append(tok)
            stem = _stem_token(tok)
            if stem not in terms and len(stem) >= 3:
                terms.append(stem)
        compiled = []
        for t in terms:
            # Prefix-friendly matching for stemmed hint words
            if t == label.lower():
                compiled.append((t, re.compile(rf"\b{re.escape(t)}\b", re.IGNORECASE)))
            else:
                compiled.append((t, re.compile(rf"\b{re.escape(t)}[a-z]*\b", re.IGNORECASE)))
        custom.append((label.title() if label.islower() else label, compiled))
    return custom


def _assign_ontology_topics(
    questions: List[ParsedQuestion],
    custom_hints: List[Tuple[str, List[Tuple[str, re.Pattern[str]]]]],
) -> List[ParsedQuestion]:
    """Match questions against user hints and canonical domain ontology."""
    unmatched: List[ParsedQuestion] = []

    for q in questions:
        # 1. Check user-supplied topic hints first (higher priority)
        best_topic: Optional[str] = None
        best_score = 0.0
        best_terms: List[str] = []

        for topic_name, matchers in custom_hints:
            matched: List[str] = []
            score = 0.0
            for term, pattern in matchers:
                if pattern.search(q.text):
                    matched.append(term)
                    # Reward exact full phrase match strongly
                    score += 3.0 if term == topic_name.lower() else 1.2
            if score > best_score:
                best_score = score
                best_topic = topic_name
                best_terms = matched

        if best_topic and best_score >= 1.2:
            q.topic = best_topic
            q.matched_keywords = best_terms
            continue

        # 2. Match against built-in canonical multi-domain ontology
        for topic_name, matchers in _COMPILED_ONTOLOGY:
            matched = []
            score = 0.0
            for term, pattern in matchers:
                if pattern.search(q.text):
                    matched.append(term)
                    # Multi-word phrases are much more specific than single words
                    word_count = len(term.split())
                    score += 2.2 if word_count >= 2 else 1.25
            if score > best_score:
                best_score = score
                best_topic = topic_name
                best_terms = matched

        if best_topic and best_score >= 1.25:
            q.topic = best_topic
            q.matched_keywords = best_terms
        else:
            unmatched.append(q)

    return unmatched


def _title_case_phrase(phrase: str) -> str:
    minor = {"of", "and", "in", "on", "to", "for", "with", "by", "at"}
    words = phrase.split()
    out = []
    for idx, w in enumerate(words):
        if len(w) <= 3 and w.isupper():
            out.append(w)
        elif w in {"dna", "rna", "sql", "cpu", "tcp", "udp", "ip", "osi", "http", "api", "ai", "ml", "dbms", "os", "oop", "uml", "gdp", "atp", "pcr"}:
            out.append(w.upper())
        elif idx > 0 and w in minor:
            out.append(w)
        else:
            out.append(w.capitalize())
    return " ".join(out)


def _cluster_unmatched_questions(unmatched: List[ParsedQuestion]) -> None:
    """Unsupervised TF-IDF + Jaccard clustering for any domain outside the built-in ontology."""
    if not unmatched:
        return

    n = len(unmatched)
    # Compute document frequency of stems and bigrams
    stem_df: Counter[str] = Counter()
    bigram_df: Counter[str] = Counter()
    stem_surface: Dict[str, Counter[str]] = defaultdict(Counter)

    for q in unmatched:
        seen_stems: Set[str] = set()
        for tok in q.tokens:
            st = _stem_token(tok)
            stem_surface[st][tok] += 1
            if st not in seen_stems:
                seen_stems.add(st)
                stem_df[st] += 1
        for bg in set(q.bigrams):
            bigram_df[bg] += 1

    # Helper to pick the canonical display word for a stem
    def display_word(stem: str) -> str:
        return stem_surface[stem].most_common(1)[0][0]

    # Prefer bigrams appearing >= 2 times as natural topic anchors
    common_bigrams = [bg for bg, cnt in bigram_df.most_common() if cnt >= 2]
    still_unassigned: List[ParsedQuestion] = []

    for q in unmatched:
        assigned = False
        q_bg_set = set(q.bigrams)
        for bg in common_bigrams:
            if bg in q_bg_set:
                q.topic = _title_case_phrase(bg)
                q.matched_keywords = [bg] + [t for t in q.tokens if t not in bg.split()][:3]
                assigned = True
                break
        if not assigned:
            still_unassigned.append(q)

    # For remaining questions, group by shared salient stem (highest DF then TF-IDF balance)
    # Build stem clusters using greedy assignment
    salient_stems = [
        (st, cnt) for st, cnt in stem_df.most_common()
        if len(st) >= 3 and cnt >= 2
    ]
    used_questions: Set[int] = set()

    for st, _cnt in salient_stems:
        members = [q for q in still_unassigned if q.index not in used_questions and st in q.stems]
        if len(members) >= 2:
            # Build a crisp label (try adding a co-occurring second stem if almost all share it)
            co_counts: Counter[str] = Counter()
            for m in members:
                for other in m.stems:
                    if other != st and len(other) >= 3:
                        co_counts[other] += 1
            label_word = display_word(st)
            label = _title_case_phrase(label_word)
            if co_counts:
                top_co, top_co_cnt = co_counts.most_common(1)[0]
                if top_co_cnt >= max(2, math.ceil(len(members) * 0.7)):
                    label = _title_case_phrase(f"{label_word} {display_word(top_co)}")
            for m in members:
                m.topic = label
                m.matched_keywords = [label_word] + [
                    t for t in m.tokens if _stem_token(t) != st
                ][:3]
                used_questions.add(m.index)

    # Singleton fallback: assign the highest-value bigram or first meaningful keyword
    for q in still_unassigned:
        if q.topic:
            continue
        if q.bigrams:
            # Pick bigram with longest non-generic words
            best_bg = max(q.bigrams, key=lambda b: len(b))
            q.topic = _title_case_phrase(best_bg)
            q.matched_keywords = best_bg.split()
        elif q.tokens:
            best_tok = max(q.tokens[:5], key=len)
            q.topic = _title_case_phrase(best_tok)
            q.matched_keywords = [best_tok]
        else:
            q.topic = "Miscellaneous"
            q.matched_keywords = []


def _find_repeated_questions(questions: Sequence[ParsedQuestion]) -> List[Dict[str, object]]:
    """Detect highly similar or repeated questions across the pasted set."""
    repeated: List[Dict[str, object]] = []
    seen_pairs: Set[Tuple[int, int]] = set()

    for i in range(len(questions)):
        qi = questions[i]
        if len(qi.stems) < 2:
            continue
        for j in range(i + 1, len(questions)):
            qj = questions[j]
            if len(qj.stems) < 2:
                continue
            union = qi.stems | qj.stems
            if not union:
                continue
            inter = qi.stems & qj.stems
            if len(inter) < 2:
                continue
            similarity = len(inter) / len(union)
            if similarity >= 0.42:
                pair_key = (qi.index, qj.index)
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)
                repeated.append({
                    "similarity": round(similarity * 100),
                    "questionA": qi.to_dict(),
                    "questionB": qj.to_dict(),
                    "sharedTerms": sorted(inter)[:6],
                })

    repeated.sort(key=lambda item: item["similarity"], reverse=True)
    return repeated[:10]


def _build_study_tips(
    top_topics: Sequence[Dict[str, object]],
    question_types: Sequence[Dict[str, object]],
    repeated_count: int,
    total_questions: int,
) -> List[str]:
    tips: List[str] = []
    if top_topics:
        first = top_topics[0]
        tips.append(
            f"Start with {first['name']} — it accounts for {first['percentage']}% of all analyzed questions ({first['frequency']}/{total_questions})."
        )
    if len(top_topics) >= 3:
        top3_share = round(sum(float(t["percentage"]) for t in top_topics[:3]), 1)
        tips.append(
            f"Focusing on the top 3 topics covers {top3_share}% of the question pool — prioritize deep revision and past paper practice here first."
        )
    if question_types:
        dominant = question_types[0]
        tips.append(
            f"Most frequent question style is \"{dominant['type']}\" ({dominant['percentage']}%). Practice structured answers tailored to this format."
        )
    if repeated_count > 0:
        tips.append(
            f"Found {repeated_count} repeated/similar question pair(s). Memorize crisp definitions, diagrams, or derivations for these recurring prompts."
        )
    if len(top_topics) >= 5:
        tips.append(
            "Use the Export Markdown/CSV button to turn these top 5 topics into a timed revision checklist."
        )
    return tips


def analyze_questions(
    raw_text: str,
    *,
    top_n: int = 5,
    topic_hints: str = "",
    max_questions: int = 500,
) -> Dict[str, object]:
    """Analyze pasted past exam questions and return ranked topics and insights."""
    questions = parse_questions(raw_text, max_questions=max_questions)
    if not questions:
        raise ValueError(
            "No valid exam questions detected. Paste at least one question (one per line or numbered)."
        )

    custom_hints = _parse_topic_hints(topic_hints)
    unmatched = _assign_ontology_topics(questions, custom_hints)
    _cluster_unmatched_questions(unmatched)

    # Group questions by assigned topic
    topic_groups: Dict[str, List[ParsedQuestion]] = defaultdict(list)
    for q in questions:
        topic_groups[q.topic or "Miscellaneous"].append(q)

    total = len(questions)
    topic_records: List[Dict[str, object]] = []
    for topic_name, items in topic_groups.items():
        freq = len(items)
        pct = round((freq / total) * 100, 1)
        total_marks = sum(q.marks for q in items if q.marks is not None)
        has_marks = any(q.marks is not None for q in items)
        year_counter: Counter[int] = Counter(q.year for q in items if q.year is not None)
        kw_counter: Counter[str] = Counter()
        for q in items:
            for kw in q.matched_keywords:
                kw_counter[kw.lower()] += 1
        years_sorted = sorted(year_counter.keys())

        topic_records.append({
            "name": topic_name,
            "frequency": freq,
            "percentage": pct,
            "totalMarks": total_marks if has_marks else None,
            "years": years_sorted,
            "yearCounts": {str(y): year_counter[y] for y in years_sorted},
            "keywords": [kw for kw, _ in kw_counter.most_common(6)],
            "questions": [q.to_dict() for q in items],
        })

    # Rank primarily by frequency, then marks, then distinct years, then alphabetical
    topic_records.sort(
        key=lambda t: (
            int(t["frequency"]),
            int(t["totalMarks"] or 0),
            len(t["years"]),
            -len(str(t["name"])),
        ),
        reverse=True,
    )

    # Assign ranks and priority labels
    for idx, rec in enumerate(topic_records, start=1):
        rec["rank"] = idx
        pct_val = float(rec["percentage"])
        if idx <= 2 or pct_val >= 20:
            rec["priority"] = "High Priority"
        elif idx <= 5 or pct_val >= 10:
            rec["priority"] = "Medium Priority"
        else:
            rec["priority"] = "Watch List"

    effective_top_n = max(1, min(top_n, 20))
    top_topics = topic_records[:effective_top_n]
    other_topics = topic_records[effective_top_n:]

    # Question type breakdown
    type_counter: Counter[str] = Counter(q.question_type for q in questions)
    question_types = [
        {
            "type": qtype,
            "count": cnt,
            "percentage": round((cnt / total) * 100, 1),
        }
        for qtype, cnt in type_counter.most_common()
    ]

    # Year trend
    overall_years: Counter[int] = Counter(q.year for q in questions if q.year is not None)
    year_trend = [
        {"year": yr, "count": overall_years[yr]}
        for yr in sorted(overall_years.keys())
    ]

    # Repeated / similar questions
    repeated = _find_repeated_questions(questions)

    total_marks_all = sum(q.marks for q in questions if q.marks is not None)
    has_any_marks = any(q.marks is not None for q in questions)

    top_coverage = round(sum(float(t["percentage"]) for t in top_topics), 1)
    summary = {
        "totalQuestions": total,
        "uniqueTopicsFound": len(topic_records),
        "topN": len(top_topics),
        "topCoveragePercentage": min(100.0, top_coverage),
        "yearsCovered": [item["year"] for item in year_trend],
        "totalMarks": total_marks_all if has_any_marks else None,
        "repeatedPairsCount": len(repeated),
        "dominantQuestionType": question_types[0]["type"] if question_types else "General",
    }

    study_tips = _build_study_tips(top_topics, question_types, len(repeated), total)

    return {
        "summary": summary,
        "topTopics": top_topics,
        "otherTopics": other_topics,
        "questionTypes": question_types,
        "yearTrend": year_trend,
        "repeatedQuestions": repeated,
        "studyTips": study_tips,
    }

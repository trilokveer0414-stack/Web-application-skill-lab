export const SAMPLE_PAPERS = [
  {
    id: "dbms",
    label: "DBMS",
    text: `--- 2022 ---
1. Explain 1NF, 2NF, 3NF, and BCNF normalization with suitable examples. (10 marks)
2. What are ACID properties? Explain each property in the context of database transactions. (8 marks)
3. Draw an ER diagram for a hospital management system showing weak entities and cardinality. (10 marks)
4. Compare B-tree and B+ tree indexing used in database file organization. (6 marks)
5. Write SQL queries using JOIN, GROUP BY, and HAVING clauses to summarize employee salaries. (8 marks)

--- 2023 ---
1. Differentiate between BCNF and Third Normal Form (3NF). Why is lossless decomposition important? (10 marks)
2. Explain two-phase locking (2PL) protocol and conflict serializability for concurrency control. (10 marks)
3. Explain functional dependency and transitive dependency with examples. (5 marks)
4. Compare relational algebra and relational calculus operations. (6 marks)
5. Write a short note on clustered and unclustered indexing. (5 marks)

--- 2024 ---
1. Explain 3NF and BCNF normalization with examples and lossless decomposition. (10 marks)
2. What are ACID properties of a transaction? Discuss isolation levels and dirty reads. (10 marks)
3. Explain log-based recovery and checkpointing in database crash recovery. (8 marks)
4. Differentiate between primary key, candidate key, and foreign key in ER modeling. (5 marks)
5. Explain timestamp ordering protocol for concurrency control in transactions. (8 marks)
6. Design SQL nested queries and triggers to maintain referential integrity. (8 marks)`,
  },
  {
    id: "os",
    label: "Operating Systems",
    text: `--- 2022 ---
1. Calculate average waiting time and turnaround time using Round Robin and SJF CPU scheduling. (10 marks)
2. What is a deadlock? Explain Coffman's four necessary conditions for deadlock. (8 marks)
3. Explain demand paging, page faults, and thrashing in virtual memory. (10 marks)
4. Describe the producer-consumer problem and solve it using semaphores. (8 marks)
5. Differentiate between user-level threads and kernel-level threads. (5 marks)

--- 2023 ---
1. Apply Banker's algorithm to check whether the system is in a safe state and avoid deadlock. (10 marks)
2. Compare LRU, FIFO, and Optimal page replacement algorithms with a reference string. (10 marks)
3. Compare FCFS, SJF, and Priority CPU scheduling algorithms with Gantt charts. (8 marks)
4. Explain the critical section problem and Peterson's algorithm for process synchronization. (8 marks)
5. Calculate total head movement using SCAN and C-SCAN disk scheduling algorithms. (6 marks)

--- 2024 ---
1. Explain Coffman's necessary conditions for deadlock and methods of deadlock prevention. (10 marks)
2. Compare paging and segmentation in memory management. What is Belady's anomaly? (8 marks)
3. Explain preemptive and non-preemptive CPU scheduling with Round Robin example. (8 marks)
4. Discuss dining philosophers problem using monitors and mutex locks. (8 marks)
5. What is a PCB (Process Control Block) and how does context switching work? (5 marks)
6. Explain TLB (Translation Lookaside Buffer) and effective memory access time in paging. (6 marks)`,
  },
  {
    id: "dsa",
    label: "Data Structures",
    text: `--- 2022 ---
1. Explain AVL tree rotations (LL, RR, LR, RL) with insertion examples. (10 marks)
2. Apply Dijkstra's algorithm to find the shortest path in a weighted graph. (10 marks)
3. Compare Merge Sort and Quick Sort based on time complexity and space complexity. (8 marks)
4. Solve the 0/1 Knapsack problem using dynamic programming. (10 marks)
5. Write an algorithm to convert an infix expression to postfix using a stack. (6 marks)

--- 2023 ---
1. Construct a Minimum Spanning Tree using Kruskal's and Prim's algorithms on a graph. (10 marks)
2. Explain binary search tree (BST) deletion cases and inorder/preorder/postorder traversals. (8 marks)
3. Solve Longest Common Subsequence (LCS) using dynamic programming tabulation. (10 marks)
4. Analyze the best, average, and worst-case time complexity of Quick Sort and Heap Sort. (8 marks)
5. Differentiate between BFS and DFS graph traversal techniques. (6 marks)

--- 2024 ---
1. Explain 0/1 Knapsack using dynamic programming versus fractional knapsack using greedy method. (10 marks)
2. Find the shortest path in a graph using Bellman-Ford and compare with Dijkstra's algorithm. (10 marks)
3. Explain Heapify operation and Heap Sort time complexity analysis. (8 marks)
4. Compare AVL trees and Binary Search Trees (BST). (5 marks)
5. Explain collision resolution techniques in hash tables: chaining and linear probing. (6 marks)`,
  },
  {
    id: "bio",
    label: "Biology",
    text: `--- 2022 ---
1. Explain the process of DNA replication, transcription, and translation in eukaryotes. (10 marks)
2. Compare mitosis and meiosis with neat labelled diagrams. (8 marks)
3. Describe the light reaction and Calvin cycle of photosynthesis. (10 marks)
4. Explain glycolysis and the Krebs cycle in cellular respiration. (8 marks)

--- 2023 ---
1. State Mendel's laws of inheritance and explain genotype versus phenotype ratios. (8 marks)
2. Describe the structure and function of mitochondria and chloroplast organelles. (6 marks)
3. Differentiate between aerobic and anaerobic cellular respiration. (6 marks)
4. Explain the role of antibodies, antigens, and T-cells in the immune system. (8 marks)

--- 2024 ---
1. Explain DNA replication and gene mutation mechanisms in molecular biology. (10 marks)
2. Describe the process of photosynthesis and factors affecting chlorophyll activity. (8 marks)
3. Explain natural selection and speciation in Darwin's theory of evolution. (6 marks)
4. Explain the structure of eukaryotic plasma membrane and active transport. (6 marks)
5. Compare meiosis and mitosis in chromosome distribution. (6 marks)`,
  },
  {
    id: "history",
    label: "Custom / History",
    text: `--- 2022 ---
1. Analyze the causes and economic consequences of the Industrial Revolution in Britain. (10 marks)
2. Discuss the role of the Printing Press in spreading Renaissance ideas across Europe. (8 marks)
3. Evaluate the impact of the Treaty of Versailles on post-war European stability. (10 marks)
4. Explain the main provisions of the Magna Carta and its influence on constitutional law. (8 marks)

--- 2023 ---
1. Examine how the Industrial Revolution transformed urban labor and factory systems. (10 marks)
2. Assess the consequences of the Treaty of Versailles in shaping the rise of fascism. (10 marks)
3. Compare the French Revolution and the American Revolution in terms of civic rights. (8 marks)
4. Discuss the trade routes and cultural exchange along the Silk Road. (6 marks)

--- 2024 ---
1. Analyze the social and economic impact of the Industrial Revolution on working families. (10 marks)
2. Discuss why the Treaty of Versailles failed to ensure lasting peace in Europe. (10 marks)
3. Explain the causes and major outcomes of the French Revolution. (8 marks)
4. Write a short note on the Silk Road maritime and overland networks. (5 marks)`,
  },
];

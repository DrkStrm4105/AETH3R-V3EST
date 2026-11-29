import { type User, type InsertUser, type QuantumAlgorithm, type InsertQuantumAlgorithm } from "@shared/schema";
import { randomUUID } from "crypto";

export interface IStorage {
  getUser(id: string): Promise<User | undefined>;
  getUserByUsername(username: string): Promise<User | undefined>;
  createUser(user: InsertUser): Promise<User>;
  
  getAllAlgorithms(): Promise<QuantumAlgorithm[]>;
  getAlgorithmById(id: number): Promise<QuantumAlgorithm | undefined>;
  getAlgorithmsByCategory(category: string): Promise<QuantumAlgorithm[]>;
  searchAlgorithms(query: string): Promise<QuantumAlgorithm[]>;
  createAlgorithm(algorithm: InsertQuantumAlgorithm): Promise<QuantumAlgorithm>;
  incrementDownloads(id: number): Promise<void>;
  rateAlgorithm(id: number, rating: number): Promise<void>;
}

export class MemStorage implements IStorage {
  private users: Map<string, User>;
  private algorithms: Map<number, QuantumAlgorithm>;
  private algorithmIdCounter: number;

  constructor() {
    this.users = new Map();
    this.algorithms = new Map();
    this.algorithmIdCounter = 1;
    this.seedAlgorithms();
  }

  private seedAlgorithms() {
    const sampleAlgorithms: InsertQuantumAlgorithm[] = [
      {
        name: "Grover's Search",
        description: "Quantum search algorithm that finds an element in an unsorted database with O(√N) complexity, providing quadratic speedup over classical algorithms.",
        category: "Search",
        complexity: "O(√N)",
        qubits: 4,
        code: `def grover_search(oracle, n_qubits):
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))
    iterations = int(np.pi/4 * np.sqrt(2**n_qubits))
    for _ in range(iterations):
        oracle(qc)
        diffusion(qc, n_qubits)
    return qc`,
        author: "Lov Grover"
      },
      {
        name: "Shor's Factoring",
        description: "Quantum algorithm for integer factorization that can break RSA encryption. Runs in polynomial time compared to exponential for classical algorithms.",
        category: "Cryptography",
        complexity: "O((log N)³)",
        qubits: 8,
        code: `def shors_algorithm(N):
    a = random.randint(2, N-1)
    if gcd(a, N) != 1:
        return gcd(a, N)
    r = quantum_period_finding(a, N)
    if r % 2 == 0:
        factor = gcd(a**(r//2) - 1, N)
        return factor`,
        author: "Peter Shor"
      },
      {
        name: "Quantum Fourier Transform",
        description: "Core building block for many quantum algorithms. Transforms quantum states to frequency domain with exponential speedup.",
        category: "Transform",
        complexity: "O(n²)",
        qubits: 3,
        code: `def qft(qc, n):
    for j in range(n):
        qc.h(j)
        for k in range(j+1, n):
            qc.cp(np.pi/2**(k-j), k, j)
    for i in range(n//2):
        qc.swap(i, n-i-1)`,
        author: "Don Coppersmith"
      },
      {
        name: "VQE - Variational Quantum Eigensolver",
        description: "Hybrid quantum-classical algorithm for finding ground state energy of molecules. Essential for quantum chemistry simulations.",
        category: "Chemistry",
        complexity: "O(N⁴)",
        qubits: 6,
        code: `def vqe(hamiltonian, ansatz, optimizer):
    def cost_function(params):
        qc = ansatz(params)
        expectation = measure_expectation(qc, hamiltonian)
        return expectation
    optimal_params = optimizer.minimize(cost_function)
    return optimal_params`,
        author: "Alberto Peruzzo"
      },
      {
        name: "QAOA - Approximate Optimization",
        description: "Quantum approximate optimization algorithm for combinatorial problems like MaxCut. Uses parameterized quantum circuits.",
        category: "Optimization",
        complexity: "O(p·m)",
        qubits: 5,
        code: `def qaoa(problem, p_layers):
    gamma = [Parameter(f'γ_{i}') for i in range(p)]
    beta = [Parameter(f'β_{i}') for i in range(p)]
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for i in range(p):
        apply_cost(qc, gamma[i])
        apply_mixer(qc, beta[i])
    return qc`,
        author: "Edward Farhi"
      },
      {
        name: "Quantum Phase Estimation",
        description: "Estimates the phase (eigenvalue) of a unitary operator. Fundamental subroutine for Shor's algorithm and quantum chemistry.",
        category: "Estimation",
        complexity: "O(1/ε)",
        qubits: 7,
        code: `def phase_estimation(U, precision):
    qc = QuantumCircuit(precision + 1)
    qc.h(range(precision))
    for i in range(precision):
        controlled_U_power(qc, U, 2**i, i)
    inverse_qft(qc, precision)
    return qc`,
        author: "Alexei Kitaev"
      },
      {
        name: "Quantum Walk Search",
        description: "Quantum random walk algorithm for graph search problems. Achieves speedup for spatial search and element distinctness.",
        category: "Search",
        complexity: "O(√N)",
        qubits: 4,
        code: `def quantum_walk(graph, target):
    coin = hadamard_coin()
    shift = shift_operator(graph)
    qc = QuantumCircuit(graph.nodes * 2)
    qc.h(range(graph.nodes))
    for _ in range(int(np.sqrt(graph.nodes))):
        qc.compose(coin)
        qc.compose(shift)
        oracle_mark(qc, target)
    return qc`,
        author: "Andris Ambainis"
      },
      {
        name: "HHL Linear Solver",
        description: "Quantum algorithm for solving linear systems Ax=b with exponential speedup. Used in machine learning and optimization.",
        category: "Linear Algebra",
        complexity: "O(log N)",
        qubits: 10,
        code: `def hhl_algorithm(A, b):
    eigenvalues = phase_estimation(A)
    controlled_rotation(eigenvalues)
    inverse_phase_estimation()
    return measure_solution()`,
        author: "Aram Harrow"
      }
    ];

    for (const algo of sampleAlgorithms) {
      const id = this.algorithmIdCounter++;
      this.algorithms.set(id, {
        ...algo,
        id,
        downloads: Math.floor(Math.random() * 500) + 50,
        rating: Math.floor(Math.random() * 3) + 3,
        createdAt: new Date()
      });
    }
  }

  async getUser(id: string): Promise<User | undefined> {
    return this.users.get(id);
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    return Array.from(this.users.values()).find(
      (user) => user.username === username,
    );
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    const id = randomUUID();
    const user: User = { ...insertUser, id };
    this.users.set(id, user);
    return user;
  }

  async getAllAlgorithms(): Promise<QuantumAlgorithm[]> {
    return Array.from(this.algorithms.values()).sort((a, b) => b.downloads - a.downloads);
  }

  async getAlgorithmById(id: number): Promise<QuantumAlgorithm | undefined> {
    return this.algorithms.get(id);
  }

  async getAlgorithmsByCategory(category: string): Promise<QuantumAlgorithm[]> {
    return Array.from(this.algorithms.values()).filter(
      (algo) => algo.category.toLowerCase() === category.toLowerCase()
    );
  }

  async searchAlgorithms(query: string): Promise<QuantumAlgorithm[]> {
    const lowerQuery = query.toLowerCase();
    return Array.from(this.algorithms.values()).filter(
      (algo) => 
        algo.name.toLowerCase().includes(lowerQuery) ||
        algo.description.toLowerCase().includes(lowerQuery) ||
        algo.category.toLowerCase().includes(lowerQuery)
    );
  }

  async createAlgorithm(insertAlgorithm: InsertQuantumAlgorithm): Promise<QuantumAlgorithm> {
    const id = this.algorithmIdCounter++;
    const algorithm: QuantumAlgorithm = {
      ...insertAlgorithm,
      id,
      downloads: 0,
      rating: 0,
      createdAt: new Date()
    };
    this.algorithms.set(id, algorithm);
    return algorithm;
  }

  async incrementDownloads(id: number): Promise<void> {
    const algo = this.algorithms.get(id);
    if (algo) {
      algo.downloads++;
      this.algorithms.set(id, algo);
    }
  }

  async rateAlgorithm(id: number, rating: number): Promise<void> {
    const algo = this.algorithms.get(id);
    if (algo) {
      algo.rating = Math.round((algo.rating + rating) / 2);
      this.algorithms.set(id, algo);
    }
  }
}

export const storage = new MemStorage();

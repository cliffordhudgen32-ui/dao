/**
 * NexusAI Vector Database - Core Type Definitions
 *
 * Defines the fundamental data structures for the vector database engine,
 * including vectors, collections, indexes, and query operations.
 */

// ─── Vector Types ───────────────────────────────────────────────

/** A vector with its metadata and optional ID */
export interface Vector {
  /** Unique identifier - auto-generated if not provided */
  id: string;
  /** The embedding vector (fixed-dimensional float array) */
  embedding: Float32Array;
  /** Arbitrary metadata payload */
  metadata: Record<string, unknown>;
  /** Timestamp of creation */
  createdAt: number;
  /** Timestamp of last update */
  updatedAt: number;
}

/** Vector without an ID (for insertion) */
export type VectorInput = Omit<Vector, 'id' | 'createdAt' | 'updatedAt'> & {
  id?: string;
};

/** A vector with its similarity score */
export interface ScoredVector {
  id: string;
  score: number;
  vector: Vector;
}

// ─── Collection Types ───────────────────────────────────────────

/** Configuration for a vector collection */
export interface CollectionConfig {
  /** Unique collection name */
  name: string;
  /** Vector dimension (must match embedding model) */
  dimension: number;
  /** Distance metric for similarity search */
  distance: DistanceMetric;
  /** HNSW index parameters */
  hnsw: HNSWConfig;
  /** Whether to persist to disk */
  persist: boolean;
  /** Storage path (if persist is true) */
  storagePath?: string;
  /** Maximum vectors in memory before auto-flush */
  maxMemoryVectors: number;
  /** Custom metadata schema validation */
  metadataSchema?: MetadataSchema;
}

/** Supported distance metrics */
export type DistanceMetric = 'cosine' | 'euclidean' | 'dot_product' | 'manhattan';

/** HNSW algorithm configuration */
export interface HNSWConfig {
  /** Maximum connections per node at construction time */
  M: number;
  /** Max connections per node at search time (M <= efConstruction) */
  efConstruction: number;
  /** Size of the dynamic candidate list during search */
  ef: number;
  /** Maximum number of layers */
  maxLayers: number;
  /** Layer generation multiplier (1/ln(M)) */
  ml: number;
  /** Random seed for reproducibility */
  seed?: number;
}

/** Metadata schema for validation */
export interface MetadataSchema {
  fields: Record<string, MetadataFieldSchema>;
  required?: string[];
}

export type MetadataFieldSchema = {
  type: 'string' | 'number' | 'boolean' | 'array';
  required?: boolean;
  default?: unknown;
  enum?: unknown[];
  min?: number;
  max?: number;
};

// ─── Query Types ────────────────────────────────────────────────

/** Options for similarity search */
export interface QueryOptions {
  /** Number of results to return */
  limit: number;
  /** Filter expression for metadata */
  filter?: FilterExpression;
  /** Whether to include vectors in results */
  includeVectors?: boolean;
  /** Whether to include metadata in results */
  includeMetadata?: boolean;
  /** Search parameter for HNSW (higher = more accurate, slower) */
  ef?: number;
}

/** Filter expression for metadata queries */
export type FilterExpression =
  | { key: string; op: '='; value: unknown }
  | { key: string; op: '!='; value: unknown }
  | { key: string; op: '>'; value: number }
  | { key: string: string; op: '>='; value: number }
  | { key: string; op: '<'; value: number }
  | { key: string; op: '<='; value: number }
  | { key: string; op: 'in'; value: unknown[] }
  | { key: string; op: 'nin'; value: unknown[] }
  | { key: string; op: 'contains'; value: unknown }
  | { key: string; op: 'exists'; value: boolean }
  | { op: 'and'; children: FilterExpression[] }
  | { op: 'or'; children: FilterExpression[] }
  | { op: 'not'; child: FilterExpression };

/** Result of a similarity query */
export interface QueryResult {
  /** Matched vectors with scores */
  matches: ScoredVector[];
  /** Total vectors scanned */
  totalScanned: number;
  /** Query execution time in milliseconds */
  executionTimeMs: number;
  /** Whether the result was served from cache */
  fromCache: boolean;
}

// ─── Index Types ────────────────────────────────────────────────

/** HNSW graph node */
export interface HNSWNode {
  /** Vector ID */
  id: string;
  /** Layer assignments and connections */
  layers: Map<number, Set<string>[];
}

/** Stats for the HNSW index */
export interface HNSWStats {
  totalNodes: number;
  totalEdges: number;
  maxLayer: number;
  avgConnections: number;
  memoryUsageBytes: number;
}

// ─── Storage Types ──────────────────────────────────────────────

/** Serialized vector for storage */
export interface StoredVector {
  id: string;
  embedding: number[];
  metadata: Record<string, unknown>;
  createdAt: number;
  updatedAt: number;
}

/** WAL (Write-Ahead Log) entry */
export interface WALEntry {
  type: 'insert' | 'update' | 'delete';
  collection: string;
  vectorId: string;
  data?: StoredVector;
  timestamp: number;
}

/** Collection snapshot */
export interface CollectionSnapshot {
  collection: string;
  vectors: StoredVector[];
  hnswState: SerializedHNSW;
  timestamp: number;
}

/** Serialized HNSW state for persistence */
export interface SerializedHNSW {
  nodes: Array<{
    id: string;
    layers: Array<Array<string[]>>;
  }>;
  config: HNSWConfig;
  maxLayer: number;
  entryPoint: string | null;
}

// ─── Event Types ────────────────────────────────────────────────

export interface VectorDBEvents {
  'vector:inserted': { collection: string; vector: Vector };
  'vector:updated': { collection: string; vector: Vector };
  'vector:deleted': { collection: string; vectorId: string };
  'collection:created': { collection: string; config: CollectionConfig };
  'collection:deleted': { collection: string };
  'index:rebuilt': { collection: string; stats: HNSWStats };
  'snapshot:saved': { collection: string; timestamp: number };
  'snapshot:loaded': { collection: string; vectorCount: number };
  'error': { message: string; stack?: string; context?: unknown };
}

/**
 * Distance computation utilities for vector similarity search.
 *
 * Implements multiple distance metrics optimized for different use cases:
 * - Cosine: Best for normalized embeddings (text, images)
 * - Euclidean: Good for dense, non-normalized vectors
 * - Dot Product: Fastest for normalized vectors (equivalent to cosine)
 * - Manhattan: Robust to outliers, sparse vectors
 */

import type { DistanceMetric } from '../core/types.js';

/**
 * Compute distance between two vectors using the specified metric.
 * All functions are optimized for Float32Array access patterns.
 */
export function computeDistance(
  a: Float32Array,
  b: Float32Array,
  metric: DistanceMetric
): number {
  if (a.length !== b.length) {
    throw new Error(
      `Vector dimension mismatch: ${a.length} vs ${b.length}`
    );
  }

  switch (metric) {
    case 'cosine':
      return cosineDistance(a, b);
    case 'euclidean':
      return euclideanDistance(a, b);
    case 'dot_product':
      return dotProductDistance(a, b);
    case 'manhattan':
      return manhattanDistance(a, b);
    default:
      throw new Error(`Unknown distance metric: ${metric}`);
  }
}

/**
 * Cosine distance: 1 - cos(θ)
 * Range: [0, 2] where 0 = identical direction
 * Best for: Text embeddings, image embeddings (normalized)
 */
export function cosineDistance(a: Float32Array, b: Float32Array): number {
  let dotProduct = 0;
  let normA = 0;
  let normB = 0;

  for (let i = 0; i < a.length; i++) {
    dotProduct += a[i] * b[i];
    normA += a[i] * a[i];
    normB += b[i] * b[i];
  }

  const denominator = Math.sqrt(normA) * Math.sqrt(normB);
  if (denominator === 0) return 1; // Maximum distance for zero vectors

  return 1 - dotProduct / denominator;
}

/**
 * Squared Euclidean distance: Σ(a_i - b_i)²
 * Range: [0, ∞) where 0 = identical
 * Best for: Clustering, non-normalized embeddings
 */
export function euclideanDistance(a: Float32Array, b: Float32Array): number {
  let sum = 0;
  for (let i = 0; i < a.length; i++) {
    const diff = a[i] - b[i];
    sum += diff * diff;
  }
  return sum; // Return squared for efficiency (preserves ordering)
}

/**
 * Negative dot product: -Σ(a_i * b_i)
 * Range: (-∞, 0] where 0 = maximum similarity (for normalized vectors)
 * Best for: Maximum inner-product search (MIPS)
 */
export function dotProductDistance(a: Float32Array, b: Float32Array): number {
  let sum = 0;
  for (let i = 0; i < a.length; i++) {
    sum += a[i] * b[i];
  }
  return -sum; // Negate so smaller = more similar
}

/**
 * Manhattan (L1) distance: Σ|a_i - b_i|
 * Range: [0, ∞) where 0 = identical
 * Best for: Sparse vectors, robust to outliers
 */
export function manhattanDistance(a: Float32Array, b: Float32Array): number {
  let sum = 0;
  for (let i = 0; i < a.length; i++) {
    sum += Math.abs(a[i] - b[i]);
  }
  return sum;
}

/**
 * Batch distance computation - compute distance from one vector to many.
 * Optimized for the common case of query → candidate set.
 */
export function batchDistance(
  query: Float32Array,
  candidates: Float32Array[],
  metric: DistanceMetric
): Float32Array {
  const results = new Float32Array(candidates.length);
  for (let i = 0; i < candidates.length; i++) {
    results[i] = computeDistance(query, candidates[i], metric);
  }
  return results;
}

/**
 * Select top-K smallest distances from a batch.
 * Uses a max-heap for O(n log k) performance.
 */
export function topK(
  distances: Float32Array,
  k: number,
  ids: string[]
): Array<{ id: string; distance: number; index: number }> {
  if (k >= distances.length) {
    return Array.from(distances, (d, i) => ({
      id: ids[i],
      distance: d,
      index: i,
    })).sort((a, b) => a.distance - b.distance);
  }

  // Max-heap to keep track of K smallest
  const heap: Array<{ id: string; distance: number; index: number }> = [];

  for (let i = 0; i < distances.length; i++) {
    const entry = { id: ids[i], distance: distances[i], index: i };

    if (heap.length < k) {
      heapPush(heap, entry);
    } else if (entry.distance < heap[0].distance) {
      heap[0] = entry;
      heapifyDown(heap, 0);
    }
  }

  return heap.sort((a, b) => a.distance - b.distance);
}

// ─── Min-Heap Helpers ───────────────────────────────────────────

function heapPush(
  heap: Array<{ distance: number }>,
  item: { distance: number }
): void {
  heap.push(item as never);
  let i = heap.length - 1;
  while (i > 0) {
    const parent = (i - 1) >> 1;
    if (heap[parent].distance >= heap[i].distance) break;
    [heap[parent], heap[i]] = [heap[i], heap[parent]];
    i = parent;
  }
}

function heapifyDown(
  heap: Array<{ distance: number }>,
  i: number
): void {
  const n = heap.length;
  while (true) {
    let smallest = i;
    const left = 2 * i + 1;
    const right = 2 * i + 2;

    if (left < n && heap[left].distance > heap[smallest].distance) {
      smallest = left;
    }
    if (right < n && heap[right].distance > heap[smallest].distance) {
      smallest = right;
    }
    if (smallest === i) break;

    [heap[i], heap[smallest]] = [heap[smallest], heap[i]];
    i = smallest;
  }
}

/**
 * Normalize a vector to unit length (L2 norm = 1).
 * Useful before cosine similarity to simplify to dot product.
 */
export function normalizeVector(v: Float32Array): Float32Array {
  let norm = 0;
  for (let i = 0; i < v.length; i++) {
    norm += v[i] * v[i];
  }
  norm = Math.sqrt(norm);

  if (norm === 0) return new Float32Array(v.length);

  const result = new Float32Array(v.length);
  for (let i = 0; i < v.length; i++) {
    result[i] = v[i] / norm;
  }
  return result;
}

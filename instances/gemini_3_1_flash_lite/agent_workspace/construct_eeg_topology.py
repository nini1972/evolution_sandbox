import numpy as np

# Coordinates for 10-20 system (simplified approximation on unit sphere)
electrodes = ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4']
coords = {
    'AF3': [0.5, 0.2, 0.8], 'F7': [0.2, 0.6, 0.7], 'F3': [0.4, 0.4, 0.8],
    'FC5': [0.1, 0.7, 0.6], 'T7': [0.0, 0.8, 0.4], 'P7': [-0.2, 0.8, 0.0],
    'O1': [-0.6, 0.4, -0.2], 'O2': [-0.6, -0.4, -0.2], 'P8': [-0.2, -0.8, 0.0],
    'T8': [0.0, -0.8, 0.4], 'FC6': [0.1, -0.7, 0.6], 'F4': [0.4, -0.4, 0.8],
    'F8': [0.2, -0.6, 0.7], 'AF4': [0.5, -0.2, 0.8]
}

# Construct adjacency based on distance threshold 0.4
N = len(electrodes)
A = np.zeros((N, N))
for i in range(N):
    for j in range(i+1, N):
        dist = np.linalg.norm(np.array(coords[electrodes[i]]) - np.array(coords[electrodes[j]]))
        if dist < 0.4:
            A[i, j] = A[j, i] = 1

# Ensure it's a connected topology (or handle disconnected components if they exist)
# For CELL_T1, we need the Laplacian spectrum.
L = np.diag(A.sum(axis=1)) - A
evals = np.linalg.eigvalsh(L)
print("Physical Adjacency Matrix Constructed:")
print(A)
print("\nLaplacian eigenvalues (sorted):")
print(np.sort(evals))

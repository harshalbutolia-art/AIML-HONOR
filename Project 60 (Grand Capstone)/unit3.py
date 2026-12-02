import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numba import vectorize, guvectorize, float64


# -----------------------------------------
# 1. Create NumPy Arrays
# -----------------------------------------

data = np.arange(1, 13, dtype=np.float64).reshape(3, 4)

print("Original Array:")
print(data)


# -----------------------------------------
# 2. Stride Manipulation
# -----------------------------------------

print("\nOriginal Array Strides:")
print(data.strides)

# Create a zero-copy strided view
strided_view = data[:, ::2]

print("\nStrided View:")
print(strided_view)

print("View Strides:", strided_view.strides)

# Sliding window view
windows = sliding_window_view(data, window_shape=2, axis=1)

print("\nSliding Window View:")
print(windows)


# -----------------------------------------
# 3. C and Fortran Memory Layout
# -----------------------------------------

c_array = np.ascontiguousarray(data)

f_array = np.asfortranarray(data)

print("\nC-Contiguous Array:")
print(c_array.flags["C_CONTIGUOUS"])

print("\nFortran-Contiguous Array:")
print(f_array.flags["F_CONTIGUOUS"])


# -----------------------------------------
# 4. NumPy Broadcasting
# -----------------------------------------

a = np.array([10, 20, 30])

b = np.array([[1], [2], [3]])

broadcast_result = a + b

print("\nBroadcasting Result:")
print(broadcast_result)


# -----------------------------------------
# 5. NumPy ufunc Methods
# -----------------------------------------

values = np.array([1, 2, 3, 4, 5, 6])

# Accumulate
accumulated = np.add.accumulate(values)

print("\nAccumulate Result:")
print(accumulated)

# Reduceat
reduced = np.add.reduceat(values, [0, 3])

print("\nReduceat Result:")
print(reduced)

# Outer
outer_result = np.multiply.outer(
    np.array([1, 2, 3]),
    np.array([4, 5])
)

print("\nOuter Result:")
print(outer_result)


# -----------------------------------------
# 6. Numba Vectorize
# -----------------------------------------

@vectorize([float64(float64)], target="parallel")
def square_number(x):
    return x * x


numbers = np.array([1, 2, 3, 4, 5], dtype=np.float64)

squared = square_number(numbers)

print("\nNumba Vectorize Result:")
print(squared)


# -----------------------------------------
# 7. Numba GUVectorize
# -----------------------------------------

@guvectorize(
    [(float64[:], float64[:])],
    "(n)->()",
    target="parallel"
)
def calculate_sum(array, result):

    total = 0.0

    for i in range(array.shape[0]):
        total += array[i]

    result[0] = total


matrix = np.array([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
], dtype=np.float64)

row_sums = calculate_sum(matrix)

print("\nNumba GUVectorize Result:")
print(row_sums)


print("\nUnit III completed successfully!")
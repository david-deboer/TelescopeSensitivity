import numpy as np

def to_numpy_array(x):
    """
    Convert a number, list, or NumPy array into a NumPy array.

    Parameters:
        x: int, float, complex, list, tuple, or np.ndarray
           The input to convert.

    Returns:
        np.ndarray: A NumPy array version of the input.
    """
    if isinstance(x, np.ndarray):
        return x
    elif isinstance(x, (int, float, complex)):
        return np.array([x])
    elif isinstance(x, (list, tuple)):
        return np.array(x)
    else:
        raise TypeError("Input must be a number, list, tuple, or NumPy array.")

import numpy as np

def smooth_data(data, window_size=5, method='moving_average'):
    """
    Smooths input data using the specified method.

    Parameters:
        data (list or np.ndarray): The input data to be smoothed.
        window_size (int): Number of points to use in smoothing window.
        method (str): Smoothing method ('moving_average', 'gaussian', 'exponential').

    Returns:
        np.ndarray: Smoothed data array.
    """
    data = np.array(data)

    if method == 'moving_average':
        # Uniform moving average
        kernel = np.ones(window_size) / window_size
        smoothed = np.convolve(data, kernel, mode='same')

    elif method == 'gaussian':
        # Gaussian weighted smoothing
        sigma = window_size / 2
        x = np.linspace(-2, 2, window_size)
        kernel = np.exp(-0.5 * (x / sigma)**2)
        kernel /= kernel.sum()
        smoothed = np.convolve(data, kernel, mode='same')

    elif method == 'exponential':
        # Exponential smoothing
        alpha = 2 / (window_size + 1)
        smoothed = np.zeros_like(data)
        smoothed[0] = data[0]
        for t in range(1, len(data)):
            smoothed[t] = alpha * data[t] + (1 - alpha) * smoothed[t - 1]

    else:
        raise ValueError("Unsupported method. Choose 'moving_average', 'gaussian', or 'exponential'.")

    return smoothed

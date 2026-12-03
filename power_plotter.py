import time
import matplotlib.pyplot as plt
from collections import deque


class PowerPlotter:
    """Simple power plotter that runs in the main thread."""
    
    def __init__(self, window_seconds=10):
        """Initialize the power plotter."""
        self.window_seconds = window_seconds
        self.data_points = deque(maxlen=1000)  # (timestamp, power) tuples
        self.fig = None
        self.ax = None
        self.line = None
        self.setup_plot()
        
    def setup_plot(self):
        """Set up the matplotlib plot."""
        plt.ion()  # Turn on interactive mode
        self.fig, self.ax = plt.subplots(figsize=(10, 6))
        self.ax.set_title('EV3 Power Consumption (Live)', fontsize=14, fontweight='bold')
        self.ax.set_xlabel('Time (seconds ago)', fontsize=12)
        self.ax.set_ylabel('Power (Watts)', fontsize=12)
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlim(-self.window_seconds, 0)
        self.ax.set_ylim(0, 15)  # Initial y-range
        
        # Create empty line
        self.line, = self.ax.plot([], [], 'b-', linewidth=2)
        
        # Show the plot window
        plt.show(block=False)
        plt.pause(0.001)  # Small pause to ensure window appears
        
    def add_data_point(self, power_watts):
        """Add a new power measurement."""
        timestamp = time.time()
        self.data_points.append((timestamp, power_watts))
        
    def update_plot(self):
        """Update the plot with recent data."""
        if not self.fig or not plt.fignum_exists(self.fig.number):
            return  # Window was closed
            
        # Get current time for filtering
        current_time = time.time()
        cutoff_time = current_time - self.window_seconds
        
        # Filter to last window_seconds of data
        timestamps = []
        power_values = []
        
        for timestamp, power in self.data_points:
            if timestamp >= cutoff_time:
                relative_time = timestamp - current_time
                timestamps.append(relative_time)
                power_values.append(power)
        
        if timestamps and power_values:
            # Update the line data
            self.line.set_data(timestamps, power_values)
            
            # Auto-scale y-axis with some padding
            y_min, y_max = min(power_values), max(power_values)
            y_range = y_max - y_min
            padding = max(y_range * 0.1, 0.5)  # At least 0.5W padding
            self.ax.set_ylim(y_min - padding, y_max + padding)
            
            # Update current power display
            self.ax.set_title(f'EV3 Power: {power_values[-1]:.2f}W (Live)', 
                             fontsize=14, fontweight='bold')
        
        # Refresh the plot
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()
        
    def close(self):
        """Close the plot window."""
        if self.fig:
            plt.close(self.fig)
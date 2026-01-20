import matplotlib.pyplot as plot
import pandas as pd

data = pd.read_csv('time.out')

print(data.describe())

# separate each method into data frames
methods = data['method'].unique()
method_data = {method: data[data['method'] == method] for method in methods}

# remove method column for each method data frame
for method in methods:
    method_data[method] = method_data[method].drop(columns=['method'])

# sort each method data frame by 'nodes'
for method in methods:
    method_data[method] = method_data[method].sort_values(by='nodes')

# Group by 'nodes' and calculate the mean time for each group
for method in methods:
    method_data[method] = method_data[method].groupby('nodes', as_index=False).mean()

# Now method_data contains the average time for each unique number of nodes

method = 'Greedy'  # Change this to plot different methods
nodes = method_data[method]['nodes']
time = method_data[method]['time']

print(method_data[method])
plot.figure(figsize=(10, 6))
# plot with a rolling and mean
# plot.plot(nodes, time, label=method)
# plot rolling average
rolling_time = time.rolling(window=5).mean()
plot.plot(nodes, rolling_time, label=f'{method} (rolling avg)', linestyle='-')


plot.xlabel('n (size of input)')
plot.ylabel('time (seconds)')
plot.title('Time Complexity of Different Methods')
plot.legend()
plot.grid(True)
plot.show()
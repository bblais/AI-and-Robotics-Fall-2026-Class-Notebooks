#!/usr/bin/env python
# coding: utf-8

# In[1]:


from Robot373.zmq import *


# In[3]:


client=setup_client(server_address="localhost:5555")


# In[4]:


touch,color,US=Sensors("touch","color",None,"us")


# In[5]:


sensor=US

print(f"Printing out the sensor value for sensor {sensor.type}...")
try:
    while True:
        print(sensor.value,end=" ")
        Wait(0.3)
except KeyboardInterrupt:
    print("done.")


# In[6]:


get_ipython().run_line_magic('matplotlib', 'inline')
import matplotlib.pyplot as plt
from IPython.display import display, clear_output
import time

# Set up the plot window
fig, ax = plt.subplots(figsize=(8, 4))
start_time = time.time()
x_vals, y_vals = [], []

try:
    while True:
        val = sensor.value
        elapsed = time.time() - start_time

        x_vals.append(elapsed)
        y_vals.append(val)

        # Keep last 50 data points to maintain performance
        if len(x_vals) > 50:
            x_vals.pop(0)
            y_vals.pop(0)

        # Clear and redraw the axis frame
        ax.clear()
        ax.plot(x_vals, y_vals, 'r-o', lw=1.5, label=f"Sensor: {sensor.type}")
        ax.set_xlabel("Elapsed Time (s)")
        ax.set_ylabel("Sensor Reading")
        ax.set_title(f"Real-Time {sensor.type.upper()} Sensor Data")
        ax.grid(True)
        ax.legend(loc="upper right")

        # Update the image in place in JupyterLab
        clear_output(wait=True)
        display(fig)

        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nData collection stopped.")
finally:
    plt.close(fig)


# In[ ]:





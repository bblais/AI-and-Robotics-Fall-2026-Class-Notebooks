#!/usr/bin/env python
# coding: utf-8

# In[1]:


from mplturtle import *


# In[3]:


reset()
for i in range(4):
    forward(60)
    right(45)

penup()
forward(30)
pendown()
left(45)
forward(42)


# In[11]:


import random

# Define your groups
groups = ['Group A: Jaiden Baglini Mason Simao Johnny Scaramuzzo',
          'Group B: Logan Brown Can Tamam',
          'Group C: Tyler Storey John Mayock',
          'Group D: Adam Costa Tommy Jensen',
          'Group E: Nick Sandberg James Seaver',
          'Group F: Matt Coviello Trent Jackson Gage Weber',
          'Group G: Matt Henricksen Samuel Tribelli',
          'Group H: Sam Tomas Johnny Moreno']

# Shuffle the groups to randomize them
all_pairs=[]

for i in range(3):

    stop=False
    while not stop:
        random.shuffle(groups)

        # Divide into 3 pairs (assuming you have an even number of groups)
        pairs = [set(groups[i:i+2]) for i in range(0, len(groups), 2)]
        stop=True
        for pair in pairs:
            if pair in all_pairs:
                stop=False


    # Print each pair
    for index, pair in enumerate(pairs):
        print(f"Pair {index + 1}: {pair}")

    all_pairs.extend(pairs)
    print("====")



# In[ ]:





#!/usr/bin/env python
# coding: utf-8

# In[5]:


move_str=input("What is your move?")


# In[6]:


move_str


# In[7]:


parts=move_str.split()
parts


# In[8]:


move=(int(parts[0]),int(parts[1]))
move


# In[9]:


def valid_moves():
    moves=[]
    for i in range(3):
        moves.append([1,4])

    return moves


# In[10]:


valid_moves()


# In[13]:


def valid_moves():
    moves=[]
    for i in range(3):
        moves.append((1,4))

    return moves


# In[14]:


valid_moves()


# In[15]:


from Game import *


# In[16]:


state=Board(6,6)
state


# In[ ]:





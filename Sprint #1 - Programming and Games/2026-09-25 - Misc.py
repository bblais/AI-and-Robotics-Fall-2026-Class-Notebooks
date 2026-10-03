#!/usr/bin/env python
# coding: utf-8

# In[1]:


from Game import *


# In[2]:


state=Board(4,5)


# In[3]:


state.shape


# In[4]:


nrows,ncols=state.shape


# In[5]:


for c in range(ncols):
    state[1,c]=5

state


# In[7]:


for row in range(-5,10):
    try:
        state[row,3]=2
    except IndexError:
        print(row)
        pass


# In[8]:


state


# In[10]:


for row in state.rows(3):
    print(row)


# In[3]:


state=Board(4,5)
state


# In[6]:


state=Board(3,3,3)
state[0,2,1]=5
state


# In[7]:


state.show_locations()


# In[ ]:





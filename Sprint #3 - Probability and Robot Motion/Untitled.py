#!/usr/bin/env python
# coding: utf-8

# In[3]:


def initial_state():
    dice=[random.randint(1,6) for range in 5]
    turn_count=0
    state=dice,turn_count


# In[4]:


initial_state()


# In[ ]:





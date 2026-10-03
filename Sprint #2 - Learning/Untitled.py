#!/usr/bin/env python
# coding: utf-8

# In[1]:


from Game import *


# In[2]:


state=Board(7,7)
for i in range(49):
    state[i]=random.choice([1,2])

state


# In[ ]:


player=2

if player==1:
    other_player=2
else:
    other_player=1

difference=0
for i in range(49):
    if state[i]==player:
        difference+=1
    elif state[i]==other_player:
        difference-=1
    else:
        pass

if difference>0:
    return 'win'
elif difference<0:
    return 'lose'
else:
    return 'stalemate'  #?



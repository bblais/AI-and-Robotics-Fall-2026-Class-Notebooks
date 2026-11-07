#!/usr/bin/env python
# coding: utf-8

# In[46]:


from Game import *


# In[47]:


c=Card(13,'S')


# In[48]:


c


# In[49]:


T=Table()


# In[50]:


T[c]=5


# In[51]:


T


# In[52]:


SaveTable(T,'test.json')


# In[53]:


T


# In[54]:


def tuple2str(var):
    from copy import deepcopy

    if not isinstance(var,(dict,UserDict)):
        return var

    print("here")
    newvar={}
    for key in var:
        print("key",key)
        if isinstance(key,tuple):  # either a board or board and player
            newtuple=[]
            for v in key:
                print("v",v)
                try:
                    len(v)
                    newtuple.append(tuple(v))
                except TypeError:
                    print("typerror",v)
                    newtuple.append(v)

            newvar[str(tuple(newtuple))]=tuple2str(var[key])
        elif isinstance(key,Card):
            newvar[(key.rank,key.suit)]=tuple2str(var[key])
        else:
            print(type(key))
            print("tuple2str",var[key])

            newvar[key]=tuple2str(var[key])


    return newvar


# In[55]:


def SaveTable(obj, filename='_memory_.json'):
    """Saves an object to disk

    Example:  Save([1,2,3])
    """
    import json,zipfile
    if filename.endswith('.zip'):
        with zipfile.ZipFile(filename, 'w', compression=zipfile.ZIP_DEFLATED) as f:
            f.writestr(filename[:-4],json.dumps(tuple2str(obj),sort_keys=True, indent=4))
    else:
        with open(filename, 'w') as f:
            json.dump(tuple2str(obj),f, sort_keys=True, indent=4,)


# In[56]:


SaveTable(T,'test.json')


# In[ ]:





# In[43]:


tuple2str(T)


# In[44]:


T2=LoadTable('test.json')


# In[45]:


T2


# In[32]:


T2[str(c)]


# In[30]:


c


# In[9]:


from Game.tables import tuple2str
tuple2str(T)


# In[33]:


deck=makedeck()


# In[34]:


hand=deck.deal(5)


# In[35]:


state=hand,deck


# In[36]:


T=Table()
T[state]=5
T


# In[37]:


SaveTable(T,'test.json')


# In[38]:


T2=LoadTable('test.json')


# In[39]:


T2


# In[ ]:





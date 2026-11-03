#!/usr/bin/env python
# coding: utf-8

# In[1]:


from Game import *


# In[2]:


deck=makedeck()


# In[4]:


hand=deck.deal(5)
hand


# In[48]:


def hand_type(hand):
    counts=[0 for i in range(13)]
    ranks=[card.rank for card in hand]
    suits=[card.suit for card in hand]

    # sort by rank
    ranks, suits = zip(*sorted(zip(ranks, suits)))

    for rank in range(1,13+1):
        counts[rank-1]=ranks.count(rank)

    if 4 in counts:
        return 'four of a kind'

    if 3 in counts and 2 in counts:
        return 'full house'

    if 3 in counts:
        return 'three of a kind'

    if counts.count(2)==2:
        return 'two pair'

    if counts.count(2)==1:
        return 'one pair'


    flush=False

    if all(suit==suits[0] for suit in suits):
        flush=True

    ranks=sorted(ranks)
    ranks2=None
    if ranks[0]==1:  # ace -- also check for ace high straight
        ranks2=ranks[:]
        ranks2[0]=14
        ranks2=sorted(ranks2)

    straight=True
    for i in range(4):
        if ranks[i+1]-ranks[i]!=1:
            straight=False


    if ranks2:
        straight=True
        for i in range(4):
            if ranks2[i+1]-ranks2[i]!=1:
                straight=False


    if straight and flush:
        if ranks[-1]==13:
            return 'royal flush'

        return 'straight flush'

    elif straight:
        return 'straight'
    elif flush:
        return 'flush'


# In[59]:


stop=False
while not stop:
    deck=makedeck()
    for i in range(10):
        hand=deck.deal(5)

        if hand_type(hand)=='straight flush':
            print(hand,"==",hand_type(hand))
            stop=True


# In[65]:


hand=[Card(1,'H'),Card(13,'H'),Card(12,'H'),Card(11,'H'),Card(10,'H'),]

ranks=[card.rank for card in hand]
ranks


# In[66]:


hand_type(hand)


# In[17]:


all(suit==suits[0] for suit in suits)


# In[21]:


ranks=[card.rank for card in hand]
suits=[card.suit for card in hand]


# In[25]:


ranks, suits = zip(*sorted(zip(ranks, suits)))


# In[26]:


ranks


# In[27]:


suits


# In[29]:


hand


# In[ ]:





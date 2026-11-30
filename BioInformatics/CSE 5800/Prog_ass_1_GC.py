
def min_skew(s): #prints indices where skew achieves a minimum in a given genome
    skew = 0
    min_skew = 0
    indices = [0] #starting at position 0
    values = {'A':0,'T':0,'G':1,'C':-1}

    for i in range(len(s)):

        skew += values[s[i]]

        if skew < min_skew: # keeps track of new minimum skew, clearing list of previous indices
            indices = [i+1]
            min_skew = skew    

        elif skew == min_skew: 
            indices.append(i+1)

    return indices

s = input()
print(*min_skew(s))
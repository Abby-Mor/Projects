

from numpy import sort


def find_motifs(s, k, d):
    " Finds all k-mers in a given sequence 's' with at most 'd' mismatches, including reverse complements."
    freq = dict() # {k-mer : # occurences}
    n = len(s)

    for i in range(n - k + 1): # Goes through and gets the initial window ready 
        current_kmer = s[i:i+k]
        current_kmer_rc = revComp(current_kmer)
        mismatches = MisMatches(current_kmer, d)
        mismatches_rc = MisMatches(current_kmer_rc, d)

        for match in mismatches:
            if match not in freq:
                freq[match] = 1
            else:
                freq[match] += 1
        for match in mismatches_rc:
            if match not in freq:
                freq[match] = 1
            else:
                freq[match] += 1

    return sort(maxFreq(freq))
def MisMatches(kmer, d):
    '''Returns set of all variations of a given k-mer with at most 'd' differences'''
    ntides = ['A','T','C','G']
    
    if d == 0:
        return {kmer}
    
    if len(kmer) == 1: #base case
        return {'A','C','T','G'}
    
    matchWithSwap = set()
    suffix = kmer[1:]
    suffix_matches = MisMatches(suffix,d) #keep cutting the suffix til its one letter

    for s in suffix_matches:
        if HamDist(suffix,s) < d:
            for val in ntides:
                matchWithSwap.add(val+s)

        else:
            matchWithSwap.add(kmer[0]+s)

    return matchWithSwap

def HamDist(g1,g2):
    '''Returns Hamming distance of two sequences of the same size'''
    count = 0 

    for i in range(len(g1)):
        if g1[i] != g2[i]:
            count += 1
            
    return count
def maxFreq(freqDict):
    '''Given a dictionary holding k-mers as keys and their # of occurences as values, returns all k-mers tied 
    for the highest frequency'''

    maxCount = 0
    frequentPatterns = []

    for key in freqDict:
        if freqDict[key] > maxCount: # If frequency of current key is higher than the current max
            maxCount = freqDict[key] # replace max
            frequentPatterns = [key] # and overwrite the current list of frequent patterns

        elif freqDict[key] == maxCount:
            frequentPatterns.append(key)

    return frequentPatterns

def revComp(s):
    '''Returns the reverse complement of a given sequence'''
    rev = ''
    dict_sub = {'A':'T', 'T':'A', 'C':'G', 'G':'C'}

    for letter in s:
        rev += dict_sub[letter]
    return rev[::-1]


def main(dna, k, d):
    '''Main function to find motifs in a given DNA sequence'''
    motifs = find_motifs(dna, k, d)
    return motifs


"""k, d, dna = input().split()
k = int(k)
d = int(d)
(print(*main(dna, k, d)))"""

print(2 and 2)
print(2 == 2)
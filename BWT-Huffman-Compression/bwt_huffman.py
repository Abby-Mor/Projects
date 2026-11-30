from multiprocessing import heap
import os
import sys
import marshal
import heapq
import itertools
import argparse
from operator import itemgetter
from functools import partial
from collections import Counter

try:
    import cPickle as pickle
except:
    import pickle

termchar = 17 # you can assume the byte 17 does not appear in the input file

# This takes a sequence of bytes over which you can iterate, msg, 
# and returns a tuple (enc,\ ring) in which enc is the ASCII representation of the 
# Huffman-encoded message (e.g. "1001011") and ring is your ``decoder ring'' needed 
# to decompress that message.
class Node: 
    def __init__(self, freq, byte=None, left=None, right=None):
        self.byte = byte
        self.freq = freq
        self.left = left
        self.right = right
    def __lt__(self, other):
        return self.freq < other.freq

def build_tree(msg):
    # Count the frequency of each character in the message
    freq = Counter(msg)
    
    # Create a priority queue (min-heap) of nodes based on frequency
    heap = []
    for b, freq in freq.items():
        node = Node(freq, byte = b)
        heap.append(node)

    heapq.heapify(heap)

    # Build the Huffman tree
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(left.freq + right.freq, left=left, right=right)
        heapq.heappush(heap, merged)

    return heap[0]  # The root of the tree

def build_code_dict(node, prefix="", code_dict=None):
    if code_dict is None:
        code_dict = {}

    if node.byte is not None: 
        code_dict[node.byte] = prefix
    else:
        build_code_dict(node.left, prefix + "0", code_dict)
        build_code_dict(node.right, prefix + "1", code_dict)

    return code_dict

def encode(msg):    
    msg = msg + bytes([termchar])
    tree = build_tree(msg)
    code_dict = build_code_dict(tree)
    encoded_msg = ""
    for b in msg:
        encoded_msg += code_dict[b]

    return (encoded_msg, tree)

# This takes a string, cmsg, which must contain only 0s and 1s, and your 
# representation of the ``decoder ring'' ring, and returns a bytearray msg which 
# is the decompressed message. 
def decode(cmsg, decoderRing):
    # Creates an array with the appropriate type so that the message can be decoded.
    byteMsg = bytearray()
    node = decoderRing

    if decoderRing.left is None and decoderRing.right is None:
        for _ in cmsg:
            byteMsg.append(decoderRing.byte)
        return byteMsg
    
    for bit in cmsg:
        if bit == '0':
            node = node.left
        else:
            node = node.right

        if node.byte is not None:  # If it's a leaf node
            byteMsg.append(node.byte)
            node = decoderRing  # Go back to the root

    if byteMsg and byteMsg[-1] == termchar:
        byteMsg = byteMsg[:-1]  # Remove the terminator character

    return byteMsg
# This takes a sequence of bytes over which you can iterate, msg, and returns a tuple (compressed, ring) 
# in which compressed is a bytearray (containing the Huffman-coded message in binary, 
# and ring is again the ``decoder ring'' needed to decompress the message.
def compress(msg, useBWT):

    if useBWT:
        msg = bwt(msg)
        msg = mtf(msg)

    encoded_msg, tree = encode(msg)
    compressed = bytearray()

    for i in range(0,len(encoded_msg),8):
        byte_str = encoded_msg[i:i+8]

        if len(byte_str) < 8:
            byte_str = byte_str + '0' * (8 - len(byte_str))
    # Initializes an array to hold the compressed message.
        compressed.append(int(byte_str, 2))

    return (compressed, tree)

# This takes a sequence of bytes over which you can iterate containing the Huffman-coded message, and the 
# decoder ring needed to decompress it.  It returns the bytearray which is the decompressed message. 
def decompress(msg, decoderRing, useBWT):
    # Creates an array with the appropriate type so that the message can be decoded.
    bitstring = ""
    for byte in msg:
        bitstring += (f"{byte:08b}")

    decompressedMsg = decode(bitstring, decoderRing)
    # before you return, you must invert the move-to-front and BWT if applicable
    # here, decompressed message should be the return value from decode()
    if useBWT:
        decompressedMsg = imtf(decompressedMsg)
        decompressedMsg = ibwt(decompressedMsg)

    return decompressedMsg

# memory efficient iBWT
def ibwt(msg):
    # I would work with a bytearray to store the IBWT output
    converted = []
    for b in msg:
        char = bytearray([b]).decode('latin-1')
        converted.append(char)
    
    msg = converted

    table = [""]*len(msg)

    for _ in range(len(msg)):
        new_table = []

        for i in range(len(msg)):
            first = msg[i]
            new_row = first + table[i] # prepend the first character to the i-th row
            new_table.append(new_row)

        table = sorted(new_table) # sort the table

    for row in table:
        if row.endswith(chr(termchar)):
            return bytearray(row[:-1], 'latin-1')

    return bytearray() # Return an empty bytearray if the terminator character is not found


# Burrows-Wheeler Transform fncs
def radix_sort(values, key, step=0):
    sortedvals = []
    radix_stack = []
    radix_stack.append((values, key, step))

    while len(radix_stack) > 0:
        values, key, step = radix_stack.pop()
        if len(values) < 2:
            for value in values:
                sortedvals.append(value)
            continue

        bins = {}
        for value in values:
            bins.setdefault(key(value, step), []).append(value)

        for k in sorted(bins.keys()):
            radix_stack.append((bins[k], key, step + 1))
    return sortedvals
            
# memory efficient BWT
def bwt(msg):
    def bw_key(text, value, step):
        return text[(value + step) % len(text)]

    msg = msg + termchar.to_bytes(1, byteorder='big')

    bwtM = bytearray()

    rs = radix_sort(range(len(msg)), partial(bw_key, msg))
    for i in rs:
        bwtM.append(msg[i - 1])

    return bwtM[::-1]

# move-to-front encoding fncs
def mtf(msg):
    # Initialise the list of characters (i.e. the dictionary)
    dictionary = bytearray(range(256))
    
    # Transformation
    compressed_text = bytearray()
    rank = 0

    # read in each character
    for c in msg:
        rank = dictionary.index(c) # find the rank of the character in the dictionary
        compressed_text.append(rank) # update the encoded text
        
        # update the dictionary
        dictionary.pop(rank)
        dictionary.insert(0, c)

    #dictionary.sort() # sort dictionary
    return compressed_text # Return the encoded text as well as the dictionary

# inverse move-to-front
def imtf(compressed_msg):
    compressed_text = compressed_msg
    dictionary = bytearray(range(256))

    decompressed_img = bytearray()

    # read in each character of the encoded text
    for i in compressed_text:
        # read the rank of the character from dictionary
        decompressed_img.append(dictionary[i])
        
        # update dictionary
        e = dictionary.pop(i)
        dictionary.insert(0, e)
        
    return decompressed_img # Return original string

if __name__=='__main__':

    # argparse is an excellent library for parsing arguments to a python program
    parser = argparse.ArgumentParser(description='<Insert a cool name for your compression algorithm> compresses '
                                                 'binary and plain text files using the Burrows-Wheeler transform, '
                                                 'move-to-front coding, and Huffman coding.')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-c', action='store_true', help='Compresses a stream of bytes (e.g. file) into a bytes.')
    group.add_argument('-d', action='store_true', help='Decompresses a compressed file back into the original input')
    group.add_argument('-v', action='store_true', help='Encodes a stream of bytes (e.g. file) into a binary string'
                                                       ' using Huffman encoding.')
    group.add_argument('-w', action='store_true', help='Decodes a Huffman encoded binary string into bytes.')
    parser.add_argument('-i', '--input', help='Input file path', required=True)
    parser.add_argument('-o', '--output', help='Output file path', required=True)
    parser.add_argument('-b', '--binary', help='Use this option if the file is binary and therefore '
                                               'do not want to use the BWT.', action='store_true')

    args = parser.parse_args()

    compressing = args.c
    decompressing = args.d
    encoding = args.v
    decoding = args.w


    infile = args.input
    outfile = args.output
    useBWT = not args.binary

    assert os.path.exists(infile)

    if compressing or encoding:
        fp = open(infile, 'rb')
        sinput = fp.read()
        fp.close()
        if compressing:
            msg, tree = compress(sinput,useBWT)
            fcompressed = open(outfile, 'wb')
            marshal.dump((pickle.dumps(tree), msg), fcompressed)
            fcompressed.close()
        else:
            msg, tree = encode(sinput)
            print(msg)
            fcompressed = open(outfile, 'wb')
            marshal.dump((pickle.dumps(tree), msg), fcompressed)
            fcompressed.close()
    else:
        fp = open(infile, 'rb')
        pck, msg = marshal.load(fp)
        tree = pickle.loads(pck)
        fp.close()
        if decompressing:
            sinput = decompress(msg, tree, useBWT)
        else:
            sinput = decode(msg, tree)
            print(sinput)
        fp = open(outfile, 'wb')
        fp.write(sinput)
        fp.close()
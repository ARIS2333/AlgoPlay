"""Original, concise adaptations of familiar interview problems; no solution hints."""
import json

EXAMPLES = [
    {
        'id':'list', 'topic':'List', 'title':'Reverse a Linked List', 'difficulty':'Easy',
        'source_url':'https://leetcode.com/problems/reverse-linked-list/',
        'statement':'You are given the head of a singly linked list. Reverse the direction of its links and return the head of the reversed list. Each node must keep its original value; change the links between nodes rather than exchanging values. An empty list should remain empty.',
        'input_format':'The list is represented by values, an array of node values in head-to-tail order. Output the values in the order of the reversed list.',
        'cases':[{'input':{'values':[3,8,2,6]},'output':[6,2,8,3],'explanation':'The last node becomes the head, and every link changes direction.'},{'input':{'values':[]},'output':[],'explanation':'There are no nodes to reverse.'}],
        'constraints':['0 ≤ number of nodes ≤ 30','Each node value is an integer between -100 and 100.']
    },
    {
        'id':'stacks', 'topic':'Stacks', 'title':'Valid Brackets', 'difficulty':'Easy',
        'source_url':'https://leetcode.com/problems/valid-parentheses/',
        'statement':'Given a string made only of (, ), [, ], { and }, determine whether its brackets are valid. Every opening bracket must be closed by the same type of bracket. Pairs must be properly nested, and a closing bracket cannot appear without a matching opening bracket.',
        'input_format':'Input text is the bracket string. Return true when every bracket belongs to a correctly nested pair, and false otherwise.',
        'cases':[{'input':{'text':'{[()]}()'},'output':True,'explanation':'All bracket types match, and the inner pairs close before the outer pairs.'},{'input':{'text':'([)]'},'output':False,'explanation':'The bracket types cross instead of nesting.'},{'input':{'text':'[['},'output':False,'explanation':'Two opening brackets are never closed.'}],
        'constraints':['1 ≤ text length ≤ 30','The only allowed characters are ()[]{}.']
    },
    {
        'id':'tree', 'topic':'Tree', 'title':'Maximum Depth of a Binary Tree', 'difficulty':'Easy',
        'source_url':'https://leetcode.com/problems/maximum-depth-of-binary-tree/',
        'statement':'Find the maximum depth of a binary tree. Depth is the number of nodes on the longest path from the root to a leaf. A leaf has no children. Return 0 for an empty tree.',
        'input_format':'Input tree is a level-order array. Read from left to right, assigning two child positions to each non-null node; null marks a missing child. Output one integer.',
        'cases':[{'input':{'tree':[8,3,10,None,6,9,14]},'output':3,'explanation':'A longest path, such as 8 → 3 → 6, contains three nodes.'},{'input':{'tree':[]},'output':0,'explanation':'An empty tree has depth zero.'}],
        'constraints':['0 ≤ number of nodes ≤ 15','Node values are integers between -100 and 100.','The level-order array represents a valid binary tree.']
    },
    {
        'id':'heaps', 'topic':'Heaps', 'title':'Kth Largest Element', 'difficulty':'Medium',
        'source_url':'https://leetcode.com/problems/kth-largest-element-in-an-array/',
        'statement':'Given an unsorted integer array values and an integer k, find the element that would occupy position k if the array were ordered from largest to smallest. Repeated values occupy separate positions: you are not looking for the kth distinct value. Explore a heap-based approach without fully sorting the input.',
        'input_format':'Input contains values and k, where k is one-based. Return the kth largest integer.',
        'cases':[{'input':{'values':[4,9,1,7,9,3],'k':3},'output':7,'explanation':'In descending order the first three values are 9, 9, and 7.'},{'input':{'values':[5],'k':1},'output':5,'explanation':'The only element is also the largest.'}],
        'constraints':['1 ≤ values length ≤ 20','1 ≤ k ≤ values length','Each value is an integer between -100 and 100.']
    },
    {
        'id':'sorting', 'topic':'Sorting', 'title':'Sort Three Colors', 'difficulty':'Medium',
        'source_url':'https://leetcode.com/problems/sort-colors/',
        'statement':'An array contains only 0, 1, and 2, representing three colors. Rearrange the array in place so that all 0s come first, followed by all 1s, then all 2s. Keep every occurrence of every value. Do not call a built-in sorting function.',
        'input_format':'Input values is the color array. Output the same array after it has been rearranged.',
        'cases':[{'input':{'values':[2,1,0,2,0,1]},'output':[0,0,1,1,2,2],'explanation':'Equal colors are grouped in the required order.'},{'input':{'values':[1,1,1]},'output':[1,1,1],'explanation':'An array containing only one color is already ordered.'}],
        'constraints':['1 ≤ values length ≤ 20','Every value is 0, 1, or 2.','Modify the array in place.']
    },
    {
        'id':'graphs', 'topic':'Graphs', 'title':'Is There a Path?', 'difficulty':'Easy',
        'source_url':'https://leetcode.com/problems/find-if-path-exists-in-graph/',
        'statement':'An undirected graph has n vertices numbered from 0 to n − 1. Each pair [u, v] in edges connects u and v in both directions. Determine whether there is any path from source to destination. Vertices may be disconnected, and the graph may contain cycles. A vertex is always reachable from itself.',
        'input_format':'Input contains n, edges, source, and destination. Return true if a path exists; otherwise return false.',
        'cases':[{'input':{'n':5,'edges':[[0,1],[1,2],[2,0],[3,4]],'source':0,'destination':2},'output':True,'explanation':'Vertices 0 and 2 are connected.'},{'input':{'n':5,'edges':[[0,1],[1,2],[3,4]],'source':0,'destination':4},'output':False,'explanation':'The source and destination lie in different connected components.'}],
        'constraints':['1 ≤ n ≤ 10','0 ≤ source, destination < n','There are no self-loops or repeated edges.']
    },
    {
        'id':'dp', 'topic':'Dynamic Programming', 'title':'Climbing Stairs', 'difficulty':'Easy',
        'source_url':'https://leetcode.com/problems/climbing-stairs/',
        'statement':'A staircase has n steps. Starting on the ground, you may climb either one or two steps with each move. Count how many distinct sequences of moves land exactly on step n. Two sequences are different when the order of their moves differs.',
        'input_format':'Input n is the number of steps. Return the number of distinct ways to reach the top.',
        'cases':[{'input':{'n':4},'output':5,'explanation':'The sequences are 1+1+1+1, 1+1+2, 1+2+1, 2+1+1, and 2+2.'},{'input':{'n':1},'output':1,'explanation':'One move of one step reaches the top.'}],
        'constraints':['1 ≤ n ≤ 20','Each move advances by exactly 1 or 2 steps.']
    }
]

def problem_text(example):
    cases='\n\n'.join(f"Example {i+1}:\nInput: {json.dumps(case['input'])}\nOutput: {json.dumps(case['output'])}\nExplanation: {case['explanation']}" for i,case in enumerate(example['cases']))
    return f"{example['title']}\n\n{example['statement']}\n\n{example['input_format']}\n\n{cases}\n\nConstraints:\n"+'\n'.join('- '+s for s in example['constraints'])

for example in EXAMPLES:
    example['problem']=problem_text(example)

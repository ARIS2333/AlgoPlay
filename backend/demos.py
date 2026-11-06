def s(target,value): return dict(op='set',target=target,value=value)
def emit(caption,focus='[]'): return dict(op='emit',caption=caption,focus=focus)
DEMOS = {
 'reverse': {
  'title':'Reverse a linked list', 'topic':'Linked lists',
  'problem':'Reverse a singly linked list in place. Preserve every node and return the new head.',
  'description':'Follow the links as each node joins a new chain. What must you remember before changing a link?',
  'sample_input':{'values':[12,7,23,9,16]},
  'questions':['What would be lost if you changed a link before remembering its successor?','Which node will become the new head?','What happens with an empty list or a single node?'],
  'views':[{'variable':'nodes','label':'Node values','kind':'array'},{'variable':'next','label':'Next pointers · index → index','kind':'links'}],
  'program':[]
 }
}
# Explicit pointer representation: stable node indices, null represented by -1.
DEMOS['reverse']['program']=[s('nodes',"input['values']"),s('next','[]'),s('i','0'),{'op':'while','test':'i < len(nodes)','body':[{'op':'append','target':'next','value':'i+1'},s('i','i+1')]},{'op':'if','test':'len(nodes)>0','then':[{'op':'put','target':'next','index':'len(nodes)-1','value':'-1'}]},s('previous','-1'),s('current','0'),{'op':'if','test':'len(nodes)==0','then':[s('current','-1')]},emit('The original chain. Follow the arrows from the current node.','[current]'),{'op':'while','test':'current != -1','body':[s('following','next[current]'),emit('Remember where the rest of the chain begins.','[current]'),{'op':'put','target':'next','index':'current','value':'previous'},emit('One link changes direction. What remains reachable?','[current]'),s('previous','current'),s('current','following'),emit('Move forward to the unprocessed part of the chain.','[current]')]},emit('The chain is reversed. The previous pointer identifies the new head.')]
DEMOS['stack']={
 'title':'Balance parentheses','topic':'Stacks','problem':'Determine whether a string containing only ( and ) is balanced using a stack.',
 'description':'Explore how unmatched opening parentheses are remembered and matched.',
 'sample_input':{'text':'(()())'},'questions':['What does each item on the stack represent?','Why is the most recent opening parenthesis matched first?','Is an empty stack sufficient before reaching the end?'],
 'views':[{'variable':'characters','label':'Input characters','kind':'array'},{'variable':'stack','label':'Unmatched openings','kind':'stack'}],
 'program':[s('characters',"input['text']"),s('stack','[]'),s('i','0'),s('balanced','True'),emit('Start with no unmatched openings.'),{'op':'while','test':'i < len(characters)','body':[{'op':'if','test':"characters[i] == '('",'then':[{'op':'append','target':'stack','value':'i'}],'else':[{'op':'if','test':'len(stack)>0','then':[{'op':'pop','target':'stack'}],'else':[s('balanced','False')]}]},emit('Observe how this character changes the unmatched openings.','[i]'),s('i','i+1')]},s('balanced','balanced and len(stack)==0'),emit('The scan is complete. Inspect the remaining stack and balance flag.')]
}
DEMOS['bfs']={
 'title':'Explore a graph breadth first','topic':'Graphs & queues','problem':'Visit all nodes reachable from a start node in a directed graph using breadth-first traversal. Each node should be visited once.',
 'description':'Watch a frontier grow, and investigate how discovery order shapes traversal.',
 'sample_input':{'graph':{'A':['B','C'],'B':['D'],'C':['D','E'],'D':[],'E':[]},'start':'A'},
 'questions':['Why do we remember nodes as soon as they enter the frontier?','What changes if the graph has a cycle?','Which nodes can never be reached from this start?'],
 'views':[{'variable':'graph','label':'Directed graph · adjacency map','kind':'graph'},{'variable':'queue','label':'Frontier · front at left','kind':'queue'},{'variable':'visited','label':'Discovered nodes','kind':'array'}],
 'program':[s('graph',"input['graph']"),s('queue',"[input['start']]"),s('visited',"[input['start']]"),emit('The start node enters the frontier.'),{'op':'while','test':'len(queue)>0','body':[{'op':'pop','target':'queue','index':'0','into':'current'},emit('Take the oldest node from the frontier.'),s('i','0'),{'op':'while','test':'i < len(graph[current])','body':[s('neighbor','graph[current][i]'),{'op':'if','test':'neighbor not in visited','then':[{'op':'append','target':'visited','value':'neighbor'},{'op':'append','target':'queue','value':'neighbor'},emit('A newly discovered neighbor joins the frontier.')]},s('i','i+1')]}]},emit('The frontier is empty. All reachable nodes have been discovered.')]
}

# Materialize the externally requested answer separately from the pointer diagram.
DEMOS['reverse']['result']='result'
DEMOS['reverse']['program'][-1:-1]=[
 s('result','[]'),s('cursor','previous'),
 {'op':'while','test':'cursor != -1','body':[
  {'op':'append','target':'result','value':'nodes[cursor]'},s('cursor','next[cursor]')]}]

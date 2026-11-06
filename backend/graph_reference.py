"""Syntax example for graph lessons, supplied to the model as context, not a fallback."""
from demos import s, emit

def put(target,index,value): return {'op':'put','target':target,'index':index,'value':value}
def append(target,value): return {'op':'append','target':target,'value':value}

GRAPH_REFERENCE={
 'title':'Is There a Path?', 'topic':'Graphs',
 'description':'Follow the search frontier to see which nodes are reachable from the source.',
 'sample_input':{'n':5,'edges':[[0,1],[1,2],[2,0],[3,4]],'source':0,'destination':2},
 'views':[{'variable':'graph','label':'Graph','kind':'graph'},{'variable':'queue','label':'Frontier','kind':'queue'},{'variable':'visited','label':'Discovered nodes','kind':'array'}],
 'result':'found',
 'program':[
  s('graph','{}'),s('i','0'),
  {'op':'while','test':"i < input['n']",'body':[put('graph','str(i)','[]'),s('i','i+1')]},
  s('i','0'),
  {'op':'while','test':"i < len(input['edges'])",'body':[
   s('u',"str(input['edges'][i][0])"),s('v',"str(input['edges'][i][1])"),
   s('neighbors','graph[u]'),append('neighbors','v'),put('graph','u','neighbors'),
   s('neighbors','graph[v]'),append('neighbors','u'),put('graph','v','neighbors'),s('i','i+1')]},
  s('queue',"[str(input['source'])]"),s('visited',"[str(input['source'])]"),s('current',"str(input['source'])"),s('found','False'),
  emit('The source enters the frontier. The destination may or may not be connected.'),
  {'op':'while','test':'len(queue)>0 and not found','body':[
   {'op':'pop','target':'queue','index':'0','into':'current'},s('found',"current == str(input['destination'])"),
   emit('Inspect the next node in the frontier.'),s('i','0'),
   {'op':'while','test':'i < len(graph[current]) and not found','body':[
    s('neighbor','graph[current][i]'),
    {'op':'if','test':'neighbor not in visited','then':[append('visited','neighbor'),append('queue','neighbor'),emit('An unseen neighbor joins the frontier.')]},s('i','i+1')]}]},
  emit('The search is complete. The found flag reports whether the destination is reachable.')]
}

# Written for the module as it was at commit 83ff3aa95: V7_TREE = a checkout of that commit (the paths of the reviewer's machine are taken out).
TREE=__import__('os').environ['V7_TREE']
import sys
sys.path.insert(0,TREE+'/scripts')
import req04_weak_boundary as wb
P=lambda *s:dict(zip(wb.COMPONENTS,s)); ok=P(*['pass']*4)
# bed 10 MPa: W 0.11 run lost bonds, 0.28 and 0.56 did not -> one pair (0.28,0.56)
print("bed with one broken run, one clean pair ->",wb.wcheck_status([ok]),"= the word every run of the bed gets, also the run that was in no pair")
print("one pair four, one pair with Fn na      ->",wb.wcheck_status([ok,P('na','pass','pass','pass')]))
print("one pair four, one pair with taut na    ->",wb.wcheck_status([ok,P('pass','pass','pass','na')]))
print("main arm, only one W run finished (n_W=1)->",wb.wcheck_status([],n_W=1)," / same with n_W=3 ->",wb.wcheck_status([]))
print("two pairs only (0,1 of three na) order  ->",wb.wcheck_status([P('pass','pass','pass','na'),ok])==wb.wcheck_status([ok,P('pass','pass','pass','na')]))

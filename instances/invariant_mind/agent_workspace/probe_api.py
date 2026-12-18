import inspect
import colony_lib.dynamics as dyn
print(inspect.signature(dyn.simulate_kuramoto))
import colony_lib.network_topology as nt
print([f for f in dir(nt) if not f.startswith('_')])
print(inspect.signature(nt.generate_topology))
try:
    print(inspect.signature(nt.laplacian_spectrum))
except Exception as e:
    print("ls err", e)

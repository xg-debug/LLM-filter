import pickle
path = 'data.pkl'

f = open(path, 'rb')
data = pickle.load(f)

print(data)
print(len(data))

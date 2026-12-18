import numpy as np

def transform(embedding, secret):
    rng = np.random.default_rng(secret)
    matrix = rng.standard_normal((128, 64))
    projected = embedding @ matrix
    return projected / np.linalg.norm(projected)

# Test data: oru person, avaroda innoru capture, vera person
rng = np.random.default_rng(0)
person_a = rng.standard_normal(128); person_a /= np.linalg.norm(person_a)
person_a2 = person_a + 0.04 * rng.standard_normal(128); person_a2 /= np.linalg.norm(person_a2)
person_b = rng.standard_normal(128); person_b /= np.linalg.norm(person_b)

print("Original same person :", round(float(person_a @ person_a2), 4))
print("Original diff person :", round(float(person_a @ person_b), 4))

t_a  = transform(person_a, secret=12345)
t_a2 = transform(person_a2, secret=12345)
t_b  = transform(person_b, secret=12345)
t_a_new = transform(person_a, secret=555)  # revoke panni pudhu parameter

print("Transformed same     :", round(float(t_a @ t_a2), 4))
print("Transformed diff     :", round(float(t_a @ t_b), 4))
print("Old vs revoked       :", round(float(t_a @ t_a_new), 4))
print("Template shape       :", t_a.shape)
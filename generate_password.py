from werkzeug.security import generate_password_hash

password = "8985200816"
hashed_password = generate_password_hash(password)

print(hashed_password)
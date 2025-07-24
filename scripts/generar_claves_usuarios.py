from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ======= clave administrador =======
password_admin = "admin123"
hash_admin = pwd_context.hash(password_admin)
print("Hash administrador:", hash_admin)

# Comprobar
password_admin_login = "admin123"
if pwd_context.verify(password_admin_login, hash_admin):
    print("✅ Login correcto")
else:
    print("❌ Contraseña incorrecta")


# ======= clave supervisor =======
password_supervisor = "user123"
hash_supervisor = pwd_context.hash(password_supervisor)
print("Hash supervisor:", hash_supervisor)

# Comprobar
password_supervisor_login = "user123"
if pwd_context.verify(password_supervisor_login, hash_supervisor):
    print("✅ Login correcto")
else:
    print("❌ Contraseña incorrecta")


# ======= clave vendedor =======
password_vendedor = "sales123"
hash_vendedor = pwd_context.hash(password_vendedor)
print("Hash vendedor:", hash_vendedor)

# Comprobar
password_vendedor_login = "sales123"
if pwd_context.verify(password_vendedor_login, hash_vendedor):
    print("✅ Login correcto")
else:
    print("❌ Contraseña incorrecta")
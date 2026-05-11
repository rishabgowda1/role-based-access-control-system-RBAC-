import streamlit as st
import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="rishab",      # Your SQL username
    password="12345",      # Your SQL password
    database="CyberSecurityRBAC"
)
cursor = conn.cursor()

st.title("🛡️ Secure RBAC Portal")

# Sidebar Login
st.sidebar.header("Login")
user_input = st.sidebar.text_input("Username")

st.sidebar.markdown("---")
st.sidebar.header("Register New User")

new_user = st.sidebar.text_input("New Username")
new_role = st.sidebar.selectbox("Select Role", [1, 2, 3], format_func=lambda x: {1:"Admin", 2:"Manager", 3:"Employee"}[x])

if st.sidebar.button("Add User"):
    try:
        # 1. Insert the new user into the database
        # Note: In a real system, you'd hash the password first!
        insert_query = "INSERT INTO Users (username, password_hash, role_id) VALUES (%s, %s, %s)"
        cursor.execute(insert_query, (new_user, "default_pass", new_role))
        
        # 2. Commit the transaction
        conn.commit()
        
        st.sidebar.success(f"User '{new_user}' added successfully!")
        
        # 3. Rerun the app to refresh the Audit Log
        st.rerun()
        
    except mysql.connector.Error as err:
        st.sidebar.error(f"Error: {err}")

if user_input:
    # Query to get the user's role and permissions
    # Change your query line to this:
    query = """
    SELECT r.role_name, p.permission_name 
    FROM Users u
    JOIN Roles r ON u.role_id = r.role_id
    JOIN Role_Permissions rp ON r.role_id = rp.role_id
    JOIN Permissions p ON rp.perm_id = p.perm_id
    WHERE LOWER(u.username) = LOWER(%s)
    """
# This forces both the database value and your input to lowercase before comparing.
    cursor.execute(query, (user_input,))
    results = cursor.fetchall()

    if results:
        role = results[0][0]
        perms = [row[1] for row in results]
        
        st.write(f"### Welcome, {user_input}!")
        st.info(f"Your Role: **{role}**")
        st.write(f"Your Permissions: {', '.join(perms)}")

        # Interface logic based on Database Permissions
        if 'Delete_Data' in perms:
            st.button("❌ Delete Sensitive Database Records", help="Admin Only")
        
        if 'Edit_Data' in perms:
            st.button("📝 Edit System Settings")
            
        st.success("You have access to: View Reports")
    else:
        st.error("User not found or Access Denied.")

# Show Audit Log at the bottom for demo purposes
if st.checkbox("Show Security Audit Log"):
    cursor.execute("SELECT * FROM Audit_Log")
    logs = cursor.fetchall()
    st.table(logs)
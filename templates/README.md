# Face Recognition System

A web-based Face Recognition System built using Python, Flask, MySQL, and the face_recognition library.

## Features

- Register new users with facial images
- Store face encodings in MySQL database
- Prevent duplicate registrations
- Recognize uploaded faces
- Display confidence percentage for matches
- View all registered users
- Simple web interface using Flask

---

## Technologies Used

- Python 3.11
- Flask
- MySQL
- face_recognition
- dlib
- NumPy
- HTML

---

## Project Structure

FaceRecognitionSystem/

├── app.py

├── db.py

├── face_utils.py

├── uploads/

├── templates/

│ ├── index.html

│ ├── register.html

│ ├── recognize.html

│ ├── result.html

│ ├── directory.html

│ └── no_match.html

├── db_test.py

├── README.md

└── venv/

---

## Database Schema

### Database

```sql
CREATE DATABASE face_db;
```

### Table

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    department VARCHAR(100),
    image_path VARCHAR(255),
    face_encoding LONGTEXT
);
```

## Installation

### 1. Clone or Download Project

```bash
git clone <repository-url>
```

or copy the project folder manually.

### 2. Create Virtual Environment

```bash
py -3.11 -m venv venv
```

### 3. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install flask
pip install numpy
pip install mysql-connector-python
pip install face_recognition
```

### 5. Start MySQL

Make sure the MySQL80 service is running.

### 6. Configure Database

Edit:

```python
db.py
```

Example:

```python
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_PASSWORD",
        database="face_db"
    )
```

### 7. Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## How It Works

### Registration

1. User enters name and department.
2. User uploads an image.
3. Face encoding is generated.
4. Encoding is stored in MySQL.

### Recognition

1. User uploads an image.
2. Face encoding is generated.
3. Stored encodings are fetched from MySQL.
4. Euclidean distance is calculated.
5. Best matching face is returned.

---

## Screenshots

Add screenshots here:

### Home Page

![Home](screenshots/home.png)

### Register User

![Register](screenshots/register.png)

### Recognize Face

![Recognize](screenshots/recognize.png)

### Result Page

![Result](screenshots/result.png)

### Registered Users

![Directory](screenshots/directory.png)

---

## Future Improvements

- Live webcam recognition
- User deletion feature
- Admin login
- Better UI using Bootstrap
- Multiple image support per user

---

## Author

Rajesh Shukla

B.Tech Student

Face Recognition System Project
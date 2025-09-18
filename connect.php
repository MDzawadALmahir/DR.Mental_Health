<?php
// Database configuration
$host = 'localhost';
$username = 'root';
$password = '';
$database = 'hr';

// Create connection
$conn = new mysqli($host, $username, $password, $database);

// Check connection
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

// Run a query to fetch data
$sql = "SELECT * FROM employees"; // Assume you have a 'users' table
$result = $conn->query($sql);

// Display data
if ($result->num_rows > 0) {
    // Output data of each row
    while($row = $result->fetch_assoc()) {
        echo "id: " . $row["employee_id"]. " - FirstName: " . $row["first_name"]. " - Email: " . $row["email"]. "<br>";
    }
} else {
    echo "No records found.";
}

$conn->close();
?>

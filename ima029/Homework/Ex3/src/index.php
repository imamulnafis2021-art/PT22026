
<?php
require_once "db.php";

$message = "";

// Add Student
if (isset($_POST['add'])) {
    $name = trim($_POST['name']);
    $email = trim($_POST['email']);
    $department = trim($_POST['department']);

    $stmt = $conn->prepare(
        "INSERT INTO students (name, email, department) VALUES (?, ?, ?)"
    );
    $stmt->bind_param("sss", $name, $email, $department);

    if ($stmt->execute()) {
        $message = "Student added successfully!";
    } else {
        $message = "Error adding student.";
    }
}

// Update Student
if (isset($_POST['update'])) {
    $id = (int) $_POST['id'];
    $name = trim($_POST['name']);
    $email = trim($_POST['email']);
    $department = trim($_POST['department']);

    $stmt = $conn->prepare(
        "UPDATE students SET name=?, email=?, department=? WHERE id=?"
    );
    $stmt->bind_param("sssi", $name, $email, $department, $id);

    if ($stmt->execute()) {
        $message = "Student updated successfully!";
    } else {
        $message = "Error updating student.";
    }
}

// Delete Student
if (isset($_GET['delete'])) {
    $id = (int) $_GET['delete'];

    $stmt = $conn->prepare("DELETE FROM students WHERE id=?");
    $stmt->bind_param("i", $id);

    if ($stmt->execute()) {
        $message = "Student deleted successfully!";
    } else {
        $message = "Error deleting student.";
    }
}

// Load student for editing
$editStudent = null;

if (isset($_GET['edit'])) {
    $id = (int) $_GET['edit'];

    $stmt = $conn->prepare("SELECT * FROM students WHERE id=?");
    $stmt->bind_param("i", $id);
    $stmt->execute();

    $editStudent = $stmt->get_result()->fetch_assoc();
}

// Get all students
$result = $conn->query("SELECT * FROM students ORDER BY id DESC");
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>

<div class="container">

    <h1>Student Management System</h1>
    <p class="subtitle">Manage student records easily</p>

    <?php if ($message): ?>
        <div class="message">
            <?= htmlspecialchars($message) ?>
        </div>
    <?php endif; ?>

    <div class="form-box">
        <h2><?= $editStudent ? "Update Student" : "Add New Student" ?></h2>

        <form method="POST">

            <?php if ($editStudent): ?>
                <input type="hidden" name="id"
                    value="<?= (int)$editStudent['id'] ?>">
            <?php endif; ?>

            <input type="text" name="name"
                placeholder="Student Name"
                value="<?= htmlspecialchars($editStudent['name'] ?? '') ?>"
                required>

            <input type="email" name="email"
                placeholder="Email Address"
                value="<?= htmlspecialchars($editStudent['email'] ?? '') ?>"
                required>

            <input type="text" name="department"
                placeholder="Department"
                value="<?= htmlspecialchars($editStudent['department'] ?? '') ?>"
                required>

            <?php if ($editStudent): ?>
                <button type="submit" name="update">Update Student</button>
                <a class="cancel" href="index.php">Cancel</a>
            <?php else: ?>
                <button type="submit" name="add">Add Student</button>
            <?php endif; ?>

        </form>
    </div>

    <div class="table-box">
        <h2>Registered Students</h2>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Department</th>
                    <th>Actions</th>
                </tr>
            </thead>

            <tbody>
                <?php while ($student = $result->fetch_assoc()): ?>
                    <tr>
                        <td><?= (int)$student['id'] ?></td>
                        <td><?= htmlspecialchars($student['name']) ?></td>
                        <td><?= htmlspecialchars($student['email']) ?></td>
                        <td><?= htmlspecialchars($student['department']) ?></td>
                        <td>
                            <a class="edit"
                               href="?edit=<?= (int)$student['id'] ?>">Edit</a>

                            <a class="delete"
                               href="?delete=<?= (int)$student['id'] ?>"
                               onclick="return confirm('Delete this student?')">
                               Delete
                            </a>
                        </td>
                    </tr>
                <?php endwhile; ?>
            </tbody>
        </table>
    </div>

</div>

</body>
</html>

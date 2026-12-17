
const coursesContainer = document.getElementById("courses");
const courseSelect = document.getElementById("courseId");
const registrationList = document.getElementById("registrationList");
const message = document.getElementById("message");

async function loadCourses() {
    try {
        const response = await fetch("/api/courses");

        if (!response.ok) {
            throw new Error("Could not load courses.");
        }

        const courses = await response.json();

        coursesContainer.replaceChildren();
        courseSelect.replaceChildren();

        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.textContent = "Choose a course";
        courseSelect.appendChild(placeholder);

        courses.forEach(course => {
            const card = document.createElement("div");
            card.className = "course";

            const title = document.createElement("h3");
            title.textContent = course.title;

            const instructor = document.createElement("p");
            instructor.textContent = "Instructor: " + course.instructor;

            const duration = document.createElement("p");
            duration.textContent = "Duration: " + course.duration;

            card.append(title, instructor, duration);
            coursesContainer.appendChild(card);

            const option = document.createElement("option");
            option.value = course.id;
            option.textContent = course.title;
            courseSelect.appendChild(option);
        });

    } catch (error) {
        coursesContainer.textContent = error.message;
    }
}

async function loadRegistrations() {
    try {
        const response = await fetch("/api/registrations");

        if (!response.ok) {
            throw new Error("Could not load registrations.");
        }

        const registrations = await response.json();
        registrationList.replaceChildren();

        registrations.forEach(registration => {
            const row = document.createElement("tr");

            [
                registration.student_name,
                registration.email,
                registration.course_title
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actionCell = document.createElement("td");
            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";
            deleteButton.className = "delete-btn";

            deleteButton.addEventListener("click", () => {
                deleteRegistration(registration.id);
            });

            actionCell.appendChild(deleteButton);
            row.appendChild(actionCell);
            registrationList.appendChild(row);
        });

    } catch (error) {
        registrationList.textContent = error.message;
    }
}

document.getElementById("registrationForm").addEventListener("submit", async event => {
    event.preventDefault();

    const data = {
        student_name: document.getElementById("studentName").value.trim(),
        email: document.getElementById("email").value.trim(),
        course_id: courseSelect.value
    };

    try {
        const response = await fetch("/api/registrations", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        const result = await response.json();

        message.textContent = result.message || result.error;
        message.style.color = response.ok ? "green" : "red";

        if (response.ok) {
            event.target.reset();
            await loadRegistrations();
        }

    } catch (error) {
        message.textContent = "Could not connect to the server.";
        message.style.color = "red";
    }
});

async function deleteRegistration(id) {
    try {
        const response = await fetch(`/api/registrations/${id}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error);
        }

        message.textContent = result.message;
        message.style.color = "green";

        await loadRegistrations();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
}

loadCourses();
loadRegistrations();

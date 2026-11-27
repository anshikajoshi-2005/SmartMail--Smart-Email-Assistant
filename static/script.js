const generateBtn = document.getElementById("generateBtn");
const clearBtn = document.getElementById("clearBtn");
const emailInput = document.getElementById("emailInput");

let currentSender = "";

document.getElementById("emailFile").addEventListener("change", async function () {
    const file = this.files[0];
    if (!file) {
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch("/upload", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        alert(data.error || "Upload failed.");
        this.value = "";
        return;
    }

    emailInput.value = data.email;
    currentSender = data.sender || "";
});

// If the user edits or pastes text by hand, the uploaded sender no longer applies.
emailInput.addEventListener("input", () => {
    currentSender = "";
});

generateBtn.addEventListener("click", async () => {
    const email = emailInput.value;

    if (email.trim() === "") {
        alert("Please enter an email.");
        return;
    }

    document.getElementById("replyText").innerText = "Generating response...";

    try {
        const response = await fetch("/process", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: email, sender: currentSender })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Server Error");
        }

        document.getElementById("priority").innerText = data.priority;
        document.getElementById("ticket").innerText = data.ticket_id;
        document.getElementById("replyText").innerText = data.reply;
        document.getElementById("trace").innerText = data.trace.join("\n");

    } catch (error) {
        console.error(error);

        document.getElementById("priority").innerText = "-";
        document.getElementById("ticket").innerText = "-";
        document.getElementById("replyText").innerText =
            "Error: Unable to generate response. Please check API quota or server logs.";
    }
});

clearBtn.addEventListener("click", () => {
    emailInput.value = "";
    currentSender = "";

    document.getElementById("priority").innerText = "-";
    document.getElementById("ticket").innerText = "-";
    document.getElementById("replyText").innerText = "Waiting for input...";
    document.getElementById("trace").innerText = "-";
});
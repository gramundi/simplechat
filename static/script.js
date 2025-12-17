// static/script.js
const userInput = document.getElementById('user-input');
const messagesDiv = document.getElementById('messages');

function appendMessage(sender, text) {
    const messageElement = document.createElement('p');
    messageElement.innerHTML = `<strong>${sender}:</strong> ${text}`;
    messagesDiv.appendChild(messageElement);
    messagesDiv.scrollTop = messagesDiv.scrollHeight; // Auto-scroll to latest
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    appendMessage('User', message);
    userInput.value = ''; // Clear input

    try {
        // Send the message to the FastAPI /chat endpoint
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ user_message: message })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const data = await response.json();
        
        // Display the AI's response
        appendMessage('AI', data.ai_response);

    } catch (error) {
        console.error('Fetch error:', error);
        appendMessage('System Error', 'Could not reach the backend API.');
    }
}

// Allow sending message with Enter key
userInput.addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});
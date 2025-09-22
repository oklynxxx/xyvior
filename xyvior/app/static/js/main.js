document.addEventListener('DOMContentLoaded', () => {
    console.log('Xyvior is ready.');

    const feedContainer = document.getElementById('feed-container');
    let isLoading = false;

    const createLessonElement = (lesson) => {
        const lessonDiv = document.createElement('div');
        lessonDiv.className = 'lesson';
        lessonDiv.dataset.lessonId = lesson.id;
        lessonDiv.dataset.topic = lesson.topic; // Store topic for deep dive

        lessonDiv.innerHTML = `
            <div class="lesson-content">
                <h1>${lesson.topic}</h1>
                <p>${lesson.content}</p>
            </div>
            <div class="actions">
                <button class="action-btn deep-dive-btn" title="Go Deeper">🚀</button>
                <button class="action-btn chat-btn" title="Ask a question">💬</button>
                <button class="action-btn like-btn" title="Like">❤️</button>
            </div>
            <div class="chat-panel">
                <div class="chat-history"></div>
                <div class="chat-input-container">
                    <input type="text" class="chat-input" placeholder="Ask a question...">
                    <button class="chat-send-btn">Send</button>
                </div>
            </div>
        `;
        return lessonDiv;
    };

    const fetchAndAppendLesson = async () => {
        if (isLoading) return;
        isLoading = true;

        try {
            const response = await fetch('/api/lessons/random');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const lesson = await response.json();
            const lessonElement = createLessonElement(lesson);
            feedContainer.appendChild(lessonElement);
        } catch (error) {
            console.error("Could not fetch a new lesson:", error);
        } finally {
            isLoading = false;
        }
    };

    feedContainer.addEventListener('scroll', () => {
        const { scrollTop, scrollHeight, clientHeight } = feedContainer;
        if (scrollHeight - scrollTop < clientHeight * 2.5) {
            fetchAndAppendLesson();
        }
    });

    // Event delegation for action buttons
    feedContainer.addEventListener('click', async (event) => {
        const target = event.target;
        const lessonElement = target.closest('.lesson');

        if (target.classList.contains('deep-dive-btn')) {
            const topic = lessonElement.dataset.topic;
            if (topic) {
                logInteraction(lessonElement.dataset.lessonId, 'deep_dive');
                window.location.href = `/deep-dive/${encodeURIComponent(topic)}`;
            }
        }

        if (target.classList.contains('like-btn')) {
            target.classList.toggle('liked');
            logInteraction(lessonElement.dataset.lessonId, 'like');
        }

        if (target.classList.contains('chat-btn')) {
            const chatPanel = lessonElement.querySelector('.chat-panel');
            chatPanel.classList.toggle('open');
        }

        if (target.classList.contains('chat-send-btn')) {
            const chatInput = lessonElement.querySelector('.chat-input');
            const question = chatInput.value.trim();
            if (question) {
                await handleSendMessage(lessonElement, question);
                chatInput.value = '';
            }
        }
    });

    // Store conversation history in a variable
    const conversationHistories = {};

    const handleSendMessage = async (lessonElement, question) => {
        const lessonId = lessonElement.dataset.lessonId;
        const chatHistory = lessonElement.querySelector('.chat-history');
        const topic = lessonElement.dataset.topic;
        const content = lessonElement.querySelector('.lesson-content p').textContent;

        if (!conversationHistories[lessonId]) {
            conversationHistories[lessonId] = [];
        }

        // Add user message to UI and history
        appendMessage(chatHistory, 'user', question);
        conversationHistories[lessonId].push({ role: 'user', content: question });

        try {
            const response = await fetch('/api/conversations/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    lesson_id: lessonId,
                    lesson_topic: topic,
                    lesson_content: content,
                    history: conversationHistories[lessonId],
                    question: question
                })
            });
            const assistantMessage = await response.json();

            // Add assistant message to UI and history
            appendMessage(chatHistory, 'assistant', assistantMessage.content);
            conversationHistories[lessonId].push({ role: 'assistant', content: assistantMessage.content });

        } catch (error) {
            console.error("Error asking question:", error);
            appendMessage(chatHistory, 'assistant', 'Sorry, something went wrong.');
        }
    };

    const appendMessage = (chatHistory, role, text) => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${role}`;
        messageDiv.dataset.role = role;
        messageDiv.textContent = text;
        chatHistory.appendChild(messageDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight; // Scroll to bottom
    };

    const logInteraction = async (lessonId, interactionType) => {
        try {
            await fetch('/api/interactions/log', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    lesson_id: lessonId,
                    interaction_type: interactionType,
                }),
            });
        } catch (error) {
            console.error('Error logging interaction:', error);
        }
    };

    // Load the first "next" lesson
    fetchAndAppendLesson();
});

// Watson RAG Assistant Frontend JavaScript

class WatsonRAGApp {
    constructor() {
        this.apiBaseUrl = '';
        this.chatMessages = document.getElementById('chat-messages');
        this.questionInput = document.getElementById('question-input');
        this.sendBtn = document.getElementById('send-btn');
        this.loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.checkSystemStatus();
        this.focusInput();
    }
    
    setupEventListeners() {
        // Send message on button click
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        
        // Send message on Enter key
        this.questionInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Enable/disable send button based on input
        this.questionInput.addEventListener('input', () => {
            const hasText = this.questionInput.value.trim().length > 0;
            this.sendBtn.disabled = !hasText;
        });
        
        // Document ingestion
        document.getElementById('ingest-btn').addEventListener('click', () => this.ingestDocuments());
        
        // Clear chat
        document.getElementById('clear-chat-btn').addEventListener('click', () => this.clearChat());
        
        // Refresh status
        document.getElementById('refresh-status-btn').addEventListener('click', () => this.checkSystemStatus());
        
        // Export chat
        document.getElementById('export-chat-btn').addEventListener('click', () => this.exportChat());
        
        // Sample questions
        document.querySelectorAll('.sample-question').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const question = e.target.getAttribute('data-question');
                this.questionInput.value = question;
                this.sendBtn.disabled = false;
                this.focusInput();
            });
        });
    }
    
    async checkSystemStatus() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            
            this.updateStatusIndicator('vector-db-status', data.vector_db_loaded, 'Vector DB');
            this.updateStatusIndicator('watsonx-status', data.watsonx_connected, 'Watson AI');
            
        } catch (error) {
            console.error('Error checking system status:', error);
            this.updateStatusIndicator('vector-db-status', false, 'Vector DB');
            this.updateStatusIndicator('watsonx-status', false, 'Watson AI');
        }
    }
    
    updateStatusIndicator(elementId, isHealthy, label) {
        const element = document.getElementById(elementId);
        element.className = `badge ${isHealthy ? 'bg-success' : 'bg-danger'}`;
        element.innerHTML = `<i class="fas fa-circle"></i> ${label}`;
    }
    
    async sendMessage() {
        const question = this.questionInput.value.trim();
        if (!question) return;
        
        // Add user message to chat
        this.addMessage(question, 'user');
        
        // Clear input and disable send button
        this.questionInput.value = '';
        this.sendBtn.disabled = true;
        
        // Show typing indicator
        const typingId = this.addTypingIndicator();
        
        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query: question })
            });
            
            const data = await response.json();
            
            // Remove typing indicator
            this.removeTypingIndicator(typingId);
            
            if (data.success) {
                this.addMessage(data.response.answer, 'assistant', data.response.source_documents);
            } else {
                this.addMessage(`Sorry, I encountered an error: ${data.error}`, 'assistant', [], true);
            }
            
        } catch (error) {
            console.error('Error sending message:', error);
            this.removeTypingIndicator(typingId);
            this.addMessage('Sorry, I encountered a network error. Please try again.', 'assistant', [], true);
        }
        
        this.focusInput();
    }
    
    addMessage(content, sender, sources = [], isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message fade-in`;
        
        const timestamp = new Date().toLocaleTimeString();
        
        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            sourcesHtml = `
                <div class="message-sources">
                    <small class="text-muted"><i class="fas fa-book me-1"></i>Sources:</small>
                    ${sources.map(source => `
                        <div class="source-item">
                            <div class="source-filename">${source.metadata.filename}</div>
                            <div class="source-content">${this.truncateText(source.content, 150)}</div>
                            ${source.metadata.similarity_score ? 
                                `<div class="similarity-score">Relevance: ${(source.metadata.similarity_score * 100).toFixed(1)}%</div>` : 
                                ''
                            }
                        </div>
                    `).join('')}
                </div>
            `;
        }
        
        messageDiv.innerHTML = `
            <div class="message-content ${isError ? 'bg-danger text-white' : ''}">
                ${sender === 'assistant' ? '<i class="fas fa-robot me-2"></i>' : ''}
                ${this.formatMessage(content)}
                ${sourcesHtml}
                <div class="message-timestamp">${timestamp}</div>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    addTypingIndicator() {
        const typingId = 'typing-' + Date.now();
        const typingDiv = document.createElement('div');
        typingDiv.id = typingId;
        typingDiv.className = 'message assistant-message';
        typingDiv.innerHTML = `
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
        
        this.chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
        return typingId;
    }
    
    removeTypingIndicator(typingId) {
        const typingElement = document.getElementById(typingId);
        if (typingElement) {
            typingElement.remove();
        }
    }
    
    async ingestDocuments() {
        const documentsDir = document.getElementById('documents-dir').value.trim();
        if (!documentsDir) {
            this.showAlert('Please specify a documents directory', 'warning');
            return;
        }
        
        this.showLoadingModal('Ingesting documents...');
        
        try {
            const response = await fetch('/api/ingest', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ documents_dir: documentsDir })
            });
            
            const data = await response.json();
            this.hideLoadingModal();
            
            if (data.success) {
                this.showAlert(`Successfully ingested ${data.documents_processed} documents with ${data.message.split(' ')[2]} chunks`, 'success');
                this.checkSystemStatus();
            } else {
                this.showAlert(`Ingestion failed: ${data.error}`, 'danger');
            }
            
        } catch (error) {
            console.error('Error ingesting documents:', error);
            this.hideLoadingModal();
            this.showAlert('Network error during document ingestion', 'danger');
        }
    }
    
    clearChat() {
        const messages = this.chatMessages.querySelectorAll('.message:not(.system-message)');
        messages.forEach(message => message.remove());
    }
    
    exportChat() {
        const messages = this.chatMessages.querySelectorAll('.message');
        let chatText = 'Watson RAG Assistant - Chat Export\\n';
        chatText += '='.repeat(50) + '\\n\\n';
        
        messages.forEach(message => {
            const content = message.querySelector('.message-content');
            const timestamp = message.querySelector('.message-timestamp');
            
            if (message.classList.contains('user-message')) {
                chatText += `USER (${timestamp?.textContent || 'Unknown time'}): ${content.textContent}\\n\\n`;
            } else if (message.classList.contains('assistant-message')) {
                chatText += `ASSISTANT (${timestamp?.textContent || 'Unknown time'}): ${content.textContent}\\n\\n`;
            } else if (message.classList.contains('system-message')) {
                chatText += `SYSTEM: ${content.textContent}\\n\\n`;
            }
        });
        
        const blob = new Blob([chatText], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `watson-rag-chat-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
    
    showLoadingModal(message) {
        document.getElementById('loading-message').textContent = message;
        this.loadingModal.show();
    }
    
    hideLoadingModal() {
        this.loadingModal.hide();
    }
    
    showAlert(message, type) {
        // Create a temporary alert
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; max-width: 400px;';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
    
    formatMessage(message) {
        // Basic markdown-like formatting
        return message
            .replace(/\\n/g, '<br>')
            .replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>')
            .replace(/\\*(.*?)\\*/g, '<em>$1</em>')
            .replace(/`(.*?)`/g, '<code>$1</code>');
    }
    
    truncateText(text, maxLength) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    focusInput() {
        this.questionInput.focus();
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new WatsonRAGApp();
});

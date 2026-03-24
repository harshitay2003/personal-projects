let currentStep = 1;
const totalSteps = 4;

// DOM elements
const steps = document.querySelectorAll('.step');
const stepCards = document.querySelectorAll('.step-content-card');
const progressFill = document.querySelector('.progress-fill');
const chatbotModal = document.getElementById('chatbot');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    updateProgress();
});

// Event listeners
function initializeEventListeners() {
    // Continue buttons
    document.querySelectorAll('.continue-btn').forEach(btn => {
        btn.addEventListener('click', nextStep);
    });

    // Previous buttons
    document.querySelectorAll('.prev-btn').forEach(btn => {
        btn.addEventListener('click', prevStep);
    });

    // Action cards
    document.querySelectorAll('.action-card').forEach(card => {
        card.addEventListener('click', function() {
            if (card.classList.contains('analytics')) {
                goToStep(4);
            } else if (card.classList.contains('chatbot')) {
                openChatbot();
            }
        });
    });
    document.querySelectorAll('.chatbot-btn').forEach(btn => {
        btn.addEventListener('click', openChatbot);
    });
    document.querySelector('.close-btn').addEventListener('click', closeChatbot);
    const uploadArea = document.querySelector('.upload-area');
    if (uploadArea) {
    uploadArea.addEventListener("click", function (e) {
        const isBrowseBtn = e.target.closest("#browseBtn");

        // Prevent simulateFileUpload if browse button was clicked
        if (isBrowseBtn) return;

        // Trigger file dialog
        fileInput.click();
    });

    // When clicking on the Browse button directly, open file dialog
    browseBtn.addEventListener("click", function (e) {
        e.stopPropagation(); // Prevent triggering uploadArea click
        fileInput.click();   // Open file dialog
    });

    // Handle file selection
    fileInput.addEventListener("change", function () {
        if (fileInput.files.length > 0) {
            const file = fileInput.files[0];
            if (file.name.endsWith(".csv")) {
                uploadFileToBackend(file); 
                // simulateFileUpload();
            } else {
                showToast("Please upload a CSV file only", "error");
            }
        }
    });

        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.style.borderColor = '#3b82f6';
            uploadArea.style.backgroundColor = '#eff6ff';
        });

        uploadArea.addEventListener('dragleave', function() {
            uploadArea.style.borderColor = '#d1d5db';
            uploadArea.style.backgroundColor = 'transparent';
        });

        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            simulateFileUpload();
        });
    }

    // Quick question buttons in chatbot
    document.querySelectorAll('.quick-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const question = btn.textContent;
            document.querySelector('.chat-input').value = question;
        });
    });

    // Send message in chatbot
    document.querySelector('.send-btn').addEventListener('click', sendMessage);
    document.querySelector('.chat-input').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Radio button interactions
    document.querySelectorAll('input[name="frequency"]').forEach(radio => {
        radio.addEventListener('change', function() {
            document.querySelectorAll('.radio-option').forEach(option => {
                option.style.borderColor = '#e5e7eb';
            });
            this.closest('.radio-option').style.borderColor = '#3b82f6';
        });
    });

    // Close modal when clicking outside
    chatbotModal.addEventListener('click', function(e) {
        if (e.target === chatbotModal) {
            closeChatbot();
        }
    });
}

// Navigation functions
function nextStep() {
    if (currentStep < totalSteps) {
        currentStep++;
        updateStep();
        updateProgress();
    }
}

function prevStep() {
    if (currentStep > 1) {
        currentStep--;
        updateStep();
        updateProgress();
    }
}

function goToStep(step) {
    if (step >= 1 && step <= totalSteps) {
        currentStep = step;
        updateStep();
        updateProgress();
    }
}

function updateStep() {
    // Hide all step cards
    stepCards.forEach(card => {
        card.classList.add('hidden');
    });

    // Show current step card
    const currentCard = document.getElementById(`step${currentStep}`);
    if (currentCard) {
        currentCard.classList.remove('hidden');
        currentCard.classList.add('fade-in');
    }

    // Update step indicators
    steps.forEach((step, index) => {
        if (index < currentStep) {
            step.classList.add('active');
        } else {
            step.classList.remove('active');
        }
    });
}

function updateProgress() {
    const progressPercentage = (currentStep / totalSteps) * 100;
    progressFill.style.width = `${progressPercentage}%`;
}

// File upload simulation
function simulateFileUpload() {
    console.log("simulate function")
    const uploadArea = document.querySelector('.upload-area');
    uploadArea.innerHTML = `
        <div style="text-align: center;">
            <i class="fas fa-check-circle" style="font-size: 4rem; color: #10b981; margin-bottom: 1rem;"></i>
            <h3 style="color: #166534;">File Uploaded Successfully!</h3>
            <p style="margin: 0.5rem 0;">data.csv</p>
            <small style="color: #6b7280;">Size: 2.3 KB</small>
        </div>
    `;
    uploadArea.style.borderColor = '#10b981';
    uploadArea.style.backgroundColor = '#f0fdf4';

    // Show success toast
    showToast('File uploaded successfully!', 'success');
}

// Chatbot functions
function openChatbot() {
    chatbotModal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeChatbot() {
    chatbotModal.classList.add('hidden');
    document.body.style.overflow = 'auto';
}

function sendMessage() {
    const input = document.querySelector('.chat-input');
    const message = input.value.trim();
    
    if (message) {
        addMessage(message, 'user');
        input.value = '';
        
        // Simulate AI response
        setTimeout(() => {
            const response = generateAIResponse(message);   
            addMessage(response, 'bot');
        }, 1000);
    }
}

function addMessage(text, sender) {
    const messagesContainer = document.querySelector('.chatbot-messages');
    const time = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-${sender === 'user' ? 'user' : 'robot'}"></i>
        </div>
        <div class="message-content">
            <p>${text}</p>
            <span class="message-time">${time}</span>
        </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function generateAIResponse(message) {
    const lowerMessage = message.toLowerCase();
    
    if (lowerMessage.includes('accuracy')) {
        return "Your model achieved 94.2% accuracy, which is excellent for forecasting. This means the model correctly predicted values within a close range 94.2% of the time.";
    } else if (lowerMessage.includes('confidence')) {
        return "The confidence intervals show the range of possible values. High confidence (>90%) means the model is very certain about its predictions.";
    } else if (lowerMessage.includes('trend')) {
        return "Your data shows a positive upward trend with approximately 12% growth expected over the forecast period. This indicates healthy business growth.";
    } else if (lowerMessage.includes('recommendation')) {
        return "Based on your forecast, I recommend: 1) Plan inventory for the projected 15% increase in December, 2) Consider marketing campaigns during low-confidence periods, 3) Monitor actual vs predicted values monthly.";
    } else if (lowerMessage.includes('hello') || lowerMessage.includes('hi')) {
        return "Hello! I'm here to help you understand your forecasting results. Feel free to ask about accuracy, trends, confidence levels, or any other aspect of your forecast.";
    } else {
        return "I understand your question. Let me help you with that. The AI model uses advanced machine learning algorithms to analyze historical patterns and generate predictions with high accuracy.";
    }
}

// Toast notification
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10b981' : '#3b82f6'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 10px 15px rgba(0,0,0,0.1);
        z-index: 1001;
        animation: slideIn 0.3s ease;
    `;
    toast.textContent = message;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 300);
    }, 3000);
}

// Add CSS animations for toast
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Smooth scrolling for better UX
function smoothScrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// Add smooth scroll when changing steps
function updateStep() {
    // Hide all step cards
    stepCards.forEach(card => {
        card.classList.add('hidden');
    });

    // Show current step card with animation
    const currentCard = document.getElementById(`step${currentStep}`);
    if (currentCard) {
        currentCard.classList.remove('hidden');
        currentCard.classList.add('fade-in');
        
        // Smooth scroll to top
        setTimeout(() => {
            smoothScrollToTop();
        }, 100);
    }

    // Update step indicators
    steps.forEach((step, index) => {
        if (index < currentStep) {
            step.classList.add('active');
        } else {
            step.classList.remove('active');
        }
    });
}

// Form validation for step 2
function validateStep2() {
    const dateField = document.querySelector('select[name="date-field"]')?.value;
    console.log(dateField)
    const targetField = document.querySelector('select[name="target-field"]')?.value;
    console.log(targetField)
    const frequency = document.querySelector('input[name="frequency"]:checked')?.value;
    console.log(frequency)
    
    return dateField && targetField && frequency;
}

// Enhanced continue button for step 2
document.addEventListener('DOMContentLoaded', function() {
    const step2ContinueBtn = document.querySelector('#step2 .continue-btn');
    if (step2ContinueBtn) {
        console.log(step2ContinueBtn)
        step2ContinueBtn.addEventListener('click', function(e) {
            console.log("button clicked")
            if (!validateStep2()) {
                e.preventDefault();
                showToast('Please fill in all required fields', 'error');
                return;
            }
            nextStep();
        });
    }
});

// Add loading states
function showLoading(element) {
    const originalText = element.textContent;
    element.textContent = 'Loading...';
    element.disabled = true;
    
    setTimeout(() => {
        element.textContent = originalText;
        element.disabled = false;
    }, 2000);
}

// Enhanced file upload with drag and drop feedback
function initializeFileUpload() {
    const uploadArea = document.querySelector('.upload-area');
    let dragCounter = 0;

    if (uploadArea) {
        uploadArea.addEventListener('dragenter', function(e) {
            e.preventDefault();
            dragCounter++;
            uploadArea.classList.add('drag-over');
        });

        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            dragCounter--;
            if (dragCounter === 0) {
                uploadArea.classList.remove('drag-over');
            }
        });

        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
        });

        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            dragCounter = 0;
            uploadArea.classList.remove('drag-over');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                const file = files[0];
                if (file.type === 'text/csv' || file.name.endsWith('.csv')) {
                    // simulateFileUpload();
                    uploadFileToBackend(file); 
                } else {
                    showToast('Please upload a CSV file only', 'error');
                }
            }
        });
    }
}

// Initialize enhanced features
document.addEventListener('DOMContentLoaded', function() {
    initializeFileUpload();
});

// Add CSS for drag over state
const dragStyles = document.createElement('style');
dragStyles.textContent = `
    .upload-area.drag-over {
        border-color: #3b82f6 !important;
        background-color: #eff6ff !important;
        transform: scale(1.02);
    }
    
    .toast-error {
        background: #ef4444 !important;
    }
`;
document.head.appendChild(dragStyles);

async function uploadFileToBackend(file) {
    console.log(file)
    const formData = new FormData();
    formData.append('file', file);


        const response = await fetch('/upload_file', {
            method: 'POST',
            body: formData,
        });
        
        const data = await response.json();

        if (data.status === 'uploaded') {
            showToast('File uploaded successfully!', 'success');
            
            // Optional: simulate upload UI again if not already done
            simulateFileUpload();

            // Allow moving to next step
            nextStep();
        } else {
            showToast(data.message || 'Upload failed. Please try again.', 'error');
        }

    } 
        
    

document.addEventListener("DOMContentLoaded", function () {
    const dateSelect = document.getElementById("dateColumnSelect");
    const customInput = document.getElementById("customDateInput");

    dateSelect.addEventListener("change", function () {
        if (dateSelect.value === "custom") {
            customInput.classList.remove("hidden");
            customInput.focus();
        } else {
            customInput.classList.add("hidden");
        }
    });
});

document.addEventListener("DOMContentLoaded", function () {
    const dateSelect = document.getElementById("targetVariableSelect");
    const customInput = document.getElementById("customtargetInput");

    dateSelect.addEventListener("change", function () {
        if (dateSelect.value === "custom") {
            customInput.classList.remove("hidden");
            customInput.focus();
        } else {
            customInput.classList.add("hidden");
        }
    });
});
document.addEventListener('DOMContentLoaded', function() {
    // DOM elements
    const messageInput = document.getElementById('message-input');
    const checkButton = document.getElementById('check-button');
    const resultDiv = document.getElementById('result');
    const predictionDiv = document.getElementById('prediction');
    const probabilityDiv = document.getElementById('probability');
    const historyList = document.getElementById('history-list');
    
    const spamExamples = document.getElementById('spam-examples');
    const hamExamples = document.getElementById('ham-examples');
    const trainButton = document.getElementById('train-button');
    const trainingStatus = document.getElementById('training-status');
    
    // History array to store recent checks
    let history = [];
    
    // Event listener for check button
    checkButton.addEventListener('click', function() {
        const message = messageInput.value.trim();
        
        if (message === '') {
            alert('Please enter a message to check.');
            return;
        }
        
        // Make API request to check if message is spam
        fetch('/check-spam', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: message })
        })
        .then(response => response.json())
        .then(data => {
            // Display result
            resultDiv.className = data.is_spam ? 'spam' : 'ham';
            resultDiv.classList.remove('hidden');
            
            predictionDiv.textContent = `Prediction: ${data.prediction.toUpperCase()}`;
            probabilityDiv.textContent = `Confidence: ${data.probability}%`;
            
            // Add to history
            addToHistory(message, data.prediction, data.probability);
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while checking the message.');
        });
    });
    
    // Event listener for train button
    trainButton.addEventListener('click', function() {
        const spamData = spamExamples.value.trim().split('\n').filter(line => line.trim() !== '');
        const hamData = hamExamples.value.trim().split('\n').filter(line => line.trim() !== '');
        
        if (spamData.length === 0 && hamData.length === 0) {
            alert('Please enter at least one example to train the model.');
            return;
        }
        
        // Create FormData object
        const formData = new FormData();
        spamData.forEach(example => {
            formData.append('spam_data', example);
        });
        hamData.forEach(example => {
            formData.append('ham_data', example);
        });
        
        // Make API request to train the model
        fetch('/train', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            // Display status
            trainingStatus.textContent = data.message;
            trainingStatus.className = data.status === 'success' ? 'success' : 'error';
            trainingStatus.classList.remove('hidden');
            
            // Clear inputs
            spamExamples.value = '';
            hamExamples.value = '';
            
            // Hide status after 3 seconds
            setTimeout(() => {
                trainingStatus.classList.add('hidden');
            }, 3000);
        })
        .catch(error => {
            console.error('Error:', error);
            trainingStatus.textContent = 'An error occurred while training the model.';
            trainingStatus.className = 'error';
            trainingStatus.classList.remove('hidden');
        });
    });
    
    // Function to add a check to history
    function addToHistory(message, prediction, probability) {
        // Create history item
        const historyItem = {
            message: message,
            prediction: prediction,
            probability: probability,
            timestamp: new Date()
        };
        
        // Add to history array
        history.unshift(historyItem);
        
        // Limit history to 5 items
        if (history.length > 5) {
            history.pop();
        }
        
        // Update history display
        updateHistoryDisplay();
    }
    
    // Function to update history display
    function updateHistoryDisplay() {
        // Clear history list
        historyList.innerHTML = '';
        
        // Add each history item to the list
        history.forEach(item => {
            const li = document.createElement('li');
            li.className = item.prediction === 'spam' ? 'spam' : 'ham';
            
            const messageSpan = document.createElement('span');
            messageSpan.textContent = truncateText(item.message, 50);
            
            const infoSpan = document.createElement('span');
            infoSpan.textContent = `${item.prediction.toUpperCase()} (${item.probability}%)`;
            
            li.appendChild(messageSpan);
            li.appendChild(infoSpan);
            
            historyList.appendChild(li);
        });
    }
    
    // Function to truncate text
    function truncateText(text, maxLength) {
        if (text.length <= maxLength) {
            return text;
        }
        return text.slice(0, maxLength) + '...';
    }
});
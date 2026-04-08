// Form submission
document.getElementById('videoForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const textPrompt = document.getElementById('textPrompt').value.trim();
    const description = document.getElementById('description').value.trim();
    const videoName = document.getElementById('videoName').value.trim();
    
    // Validation
    if (!textPrompt) {
        showError('Please enter an image prompt');
        return;
    }
    
    if (!description) {
        showError('Please enter a video description');
        return;
    }
    
    // Disable form and show status
    document.getElementById('generateBtn').disabled = true;
    showStatus('Generating your video... This may take 2-5 minutes.');
    
    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text_prompt: textPrompt,
                description: description,
                video_name: videoName
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showSuccess(data);
            await loadVideos();
        } else {
            showError(data.message || 'Failed to generate video');
        }
    } catch (error) {
        showError(`Error: ${error.message}`);
    } finally {
        document.getElementById('generateBtn').disabled = false;
        hideStatus();
    }
});

// Show status message
function showStatus(message) {
    const container = document.getElementById('statusContainer');
    const statusMessage = document.getElementById('statusMessage');
    statusMessage.textContent = message;
    container.style.display = 'block';
    document.getElementById('resultContainer').style.display = 'none';
}

// Hide status message
function hideStatus() {
    document.getElementById('statusContainer').style.display = 'none';
}

// Show success message
function showSuccess(result) {
    const container = document.getElementById('resultContainer');
    const alert = document.getElementById('successAlert');
    const message = document.getElementById('successMessage');
    const downloadBtn = document.getElementById('downloadBtn');
    
    message.textContent = `Your video "${result.video_name}" has been created. Duration: ${Math.round(result.duration)} seconds. It's saved locally in the videos folder.`;
    downloadBtn.href = `/download/${result.video_name}`;
    
    alert.style.display = 'block';
    document.getElementById('errorAlert').style.display = 'none';
    container.style.display = 'block';
    
    // Reset form
    document.getElementById('videoForm').reset();
}

// Show error message
function showError(message) {
    const container = document.getElementById('resultContainer');
    const alert = document.getElementById('errorAlert');
    const errorMessage = document.getElementById('errorMessage');
    
    errorMessage.textContent = message;
    
    alert.style.display = 'block';
    document.getElementById('successAlert').style.display = 'none';
    container.style.display = 'block';
}

// Load videos list
async function loadVideos() {
    try {
        const response = await fetch('/videos');
        const data = await response.json();
        
        const videosList = document.getElementById('videosList');
        
        if (!data.videos || data.videos.length === 0) {
            videosList.innerHTML = '<p class="empty-message">No videos yet. Create one above!</p>';
            return;
        }
        
        videosList.innerHTML = data.videos.map(video => `
            <div class="video-item">
                <h4 title="${video.name}">${video.name}</h4>
                <div class="video-info">
                    <p>Size: ${formatFileSize(video.size)}</p>
                    <p>Created: ${new Date(video.created * 1000).toLocaleDateString()}</p>
                </div>
                <div class="video-actions">
                    <a href="/download/${video.name}" class="download-btn" download>⬇️ Download</a>
                    <button class="delete-btn" onclick="deleteVideo('${video.name}')">🗑️ Delete</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading videos:', error);
        document.getElementById('videosList').innerHTML = `<p style="color: red;">Error loading videos: ${error.message}</p>`;
    }
}

// Delete video
async function deleteVideo(filename) {
    if (!confirm(`Are you sure you want to delete "${filename}"?`)) {
        return;
    }
    
    try {
        const response = await fetch(`/delete/${filename}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert(`"${filename}" deleted successfully`);
            await loadVideos();
        } else {
            alert(`Error: ${data.error || 'Failed to delete video'}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Load videos on page load
document.addEventListener('DOMContentLoaded', loadVideos);

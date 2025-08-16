async function startCapture() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const captureButton = document.getElementById('captureButton');
    const submitButton = document.getElementById('submitButton');
    const faceDataInput = document.getElementById('faceData');

    // Show video feed
    video.style.display = 'block';
    captureButton.style.display = 'none';

    // Access webcam
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
    } catch (err) {
        console.error("Error accessing webcam:", err);
        alert("Could not access webcam. Please allow camera access.");
        video.style.display = 'none';
        captureButton.style.display = 'block';
        return;
    }

    // Capture on click
    video.onclick = () => {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext('2d').drawImage(video, 0, 0);
        const imageData = canvas.toDataURL('image/png');
        faceDataInput.value = imageData;
        video.srcObject.getTracks().forEach(track => track.stop()); // Stop webcam
        video.style.display = 'none';
        submitButton.style.display = 'block';
    };
}
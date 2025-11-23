document.addEventListener('DOMContentLoaded', () => {
    const typeBtn = document.getElementById('typeBtn');
    const stopBtn = document.getElementById('stopBtn');
    const statusBadge = document.getElementById('statusBadge');
    const codeInput = document.getElementById('codeInput');
    const delayInput = document.getElementById('delayInput');
    const speedInput = document.getElementById('speedInput');

    let statusInterval;

    function updateStatus(status) {
        statusBadge.textContent = status.replace('_', ' ').toUpperCase();
        statusBadge.className = `status-badge ${status}`;
        
        if (status === 'idle') {
            typeBtn.disabled = false;
            stopBtn.disabled = true;
            codeInput.disabled = false;
        } else {
            typeBtn.disabled = true;
            stopBtn.disabled = false;
            codeInput.disabled = true;
        }
    }

    async function fetchStatus() {
        try {
            const res = await fetch('/api/status');
            const data = await res.json();
            updateStatus(data.status);
        } catch (e) {
            console.error("Failed to fetch status", e);
        }
    }

    typeBtn.addEventListener('click', async () => {
        const code = codeInput.value;
        const delay = parseFloat(delayInput.value);
        const speed = parseFloat(speedInput.value);

        if (!code) return alert("Please enter some code!");

        try {
            const res = await fetch('/api/type', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code, delay, speed })
            });
            const data = await res.json();
            updateStatus(data.status);
        } catch (e) {
            alert("Error starting typer");
        }
    });

    stopBtn.addEventListener('click', async () => {
        try {
            await fetch('/api/stop', { method: 'POST' });
            updateStatus('idle'); // Optimistic update
        } catch (e) {
            alert("Error stopping");
        }
    });

    // Poll status every 500ms
    statusInterval = setInterval(fetchStatus, 500);
    fetchStatus(); // Initial call
});

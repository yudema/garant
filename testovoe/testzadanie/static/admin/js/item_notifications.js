(function() {
    const userId = window.USER_ID;
    if (!userId) return;
    const wsScheme = window.location.protocol === "https:" ? "wss" : "ws";
    const wsPath = `${wsScheme}://${window.location.host}/ws/notifications/`;
    const socket = new WebSocket(wsPath);
    socket.onmessage = function(e) {
        const data = JSON.parse(e.data);
        showNotification(data.message);
    };
    function showNotification(message) {
        const notif = document.createElement('div');
        notif.className = 'item-notification';
        notif.textContent = message;
        notif.style.position = 'fixed';
        notif.style.top = '20px';
        notif.style.right = '20px';
        notif.style.background = '#323232';
        notif.style.color = '#fff';
        notif.style.padding = '12px 24px';
        notif.style.borderRadius = '6px';
        notif.style.zIndex = 9999;
        notif.style.boxShadow = '0 2px 8px rgba(0,0,0,0.2)';
        document.body.appendChild(notif);
        setTimeout(() => {
            notif.remove();
        }, 4000);
    }
})();

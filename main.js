// Navigation and UI interactions
function handleMenuClick() {
    document.getElementById('menu_toggle').click();
}

// Add smooth transitions for content shifts
document.addEventListener('DOMContentLoaded', function() {
    const mainContent = document.querySelector('.main-content');
    const sidePanel = document.querySelector('.side-panel');
    
    // Add transition class for smooth animations
    setTimeout(() => {
        mainContent.style.transition = 'margin-left 0.3s ease-out';
        sidePanel.style.transition = 'transform 0.3s ease-out';
    }, 100);
});
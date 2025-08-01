// Add smooth scrolling and interactive features
document.addEventListener('DOMContentLoaded', function() {
    // Add loading animation to GitHub button
    const githubBtn = document.querySelector('.github-btn');
    if (githubBtn) {
        githubBtn.addEventListener('click', function() {
            this.style.opacity = '0.7';
            this.style.transform = 'scale(0.98)';
            
            // Add loading text
            const originalText = this.querySelector('span').textContent;
            this.querySelector('span').textContent = 'Connecting to GitHub...';
            
            // Reset after a delay (in case of error)
            setTimeout(() => {
                this.style.opacity = '1';
                this.style.transform = 'scale(1)';
                this.querySelector('span').textContent = originalText;
            }, 5000);
        });
    }
    
    // Add hover effects to feature cards
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Add smooth transitions to all interactive elements
    const interactiveElements = document.querySelectorAll('a, button, .github-btn, .logout-btn');
    interactiveElements.forEach(element => {
        element.style.transition = 'all 0.3s ease';
    });
    
    // Add parallax effect to background circles
    const circles = document.querySelectorAll('.circle');
    window.addEventListener('scroll', function() {
        const scrolled = window.pageYOffset;
        circles.forEach((circle, index) => {
            const speed = 0.5 + (index * 0.1);
            circle.style.transform = `translateY(${scrolled * speed}px)`;
        });
    });
    
    // Add typing animation to welcome text
    const welcomeText = document.querySelector('.welcome-section h1');
    if (welcomeText) {
        const text = welcomeText.textContent;
        welcomeText.textContent = '';
        let i = 0;
        
        function typeWriter() {
            if (i < text.length) {
                welcomeText.textContent += text.charAt(i);
                i++;
                setTimeout(typeWriter, 100);
            }
        }
        
        // Start typing animation after a short delay
        setTimeout(typeWriter, 500);
    }
}); 
document.addEventListener('DOMContentLoaded', () => {
  // Navigation functionality
  const nav = document.querySelector('.nav');
  const navToggle = document.querySelector('.nav-toggle');
  const navMenu = document.querySelector('.nav-menu');
  
  // Mobile menu: one source of truth for the open state, mirrored to aria-expanded
  const setMenuOpen = (open) => {
    if (!navToggle || !navMenu) return;
    navMenu.classList.toggle('active', open);
    navToggle.classList.toggle('active', open);
    navToggle.setAttribute('aria-expanded', String(open));
  };

  if (navToggle && navMenu) {
    // A native <button> already handles Enter and Space as clicks
    navToggle.addEventListener('click', () => {
      setMenuOpen(!navMenu.classList.contains('active'));
    });

    // Escape closes the menu and returns focus to the toggle
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && navMenu.classList.contains('active')) {
        setMenuOpen(false);
        navToggle.focus();
      }
    });
  }

  // Smooth scrolling for anchor links with keyboard support
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    const handleNavigation = (e) => {
      e.preventDefault();
      const targetId = anchor.getAttribute('href');
      
      if (targetId === '#') return;
      
      const targetElement = document.querySelector(targetId);
      if (targetElement) {
        // Close mobile menu if open
        setMenuOpen(false);
        
        targetElement.scrollIntoView({
          behavior: 'auto', // CSS scroll-behavior decides, so prefers-reduced-motion is respected
          block: 'start'
        });
      }
    };

    anchor.addEventListener('click', handleNavigation);
    anchor.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        handleNavigation(e);
      }
    });
  });

  // Navigation highlight on scroll
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.nav-link');

  const observerOptions = {
    root: null,
    rootMargin: '-20% 0px -60% 0px',
    threshold: 0
  };

  const observerCallback = (entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        // Remove active class from all links
        navLinks.forEach(link => link.classList.remove('active'));
        
        // Add active class to corresponding link
        const activeLink = document.querySelector(`.nav-link[href="#${entry.target.id}"]`);
        if (activeLink) {
          activeLink.classList.add('active');
        }
      }
    });
  };

  const observer = new IntersectionObserver(observerCallback, observerOptions);
  sections.forEach(section => observer.observe(section));

  // Handle nav background on scroll
  const updateNavBackground = () => {
    if (window.scrollY > 50) {
      nav.classList.add('nav-scrolled');
    } else {
      nav.classList.remove('nav-scrolled');
    }
  };

  window.addEventListener('scroll', () => {
    requestAnimationFrame(updateNavBackground);
  });

  // Initialize nav background state
  updateNavBackground();
});

// Small app JS: init AOS and handle print
document.addEventListener('DOMContentLoaded', function(){
  if(window.AOS){ AOS.init({ duration: 700, once: true }); }

  document.querySelectorAll('[data-action="print"]').forEach(function(btn){
    btn.addEventListener('click', function(e){
      e.preventDefault();
      // add subtle print animation class
      document.body.classList.add('printing');
      setTimeout(function(){ window.print(); document.body.classList.remove('printing'); }, 200);
    });
  });
});

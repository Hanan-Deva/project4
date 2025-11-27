document.addEventListener('DOMContentLoaded', function () {
    console.log("DOM loaded");

    const form = document.querySelector('#new-post-form');
    if (form) {
        form.onsubmit = function (e) {
            e.preventDefault();
            const content = document.querySelector('#new-post-content').value;

            fetch('/post', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ content: content })
            })
            .then(response => response.json())
            .then(result => {
                console.log(result);
                alert(result.message || result.error || "Something happened.");
                document.querySelector('#new-post-content').value = '';
                location.reload();  // يعيد تحميل الصفحة بعد البوست
            });
        };
    }
});

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


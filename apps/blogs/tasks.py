from celery import shared_task

from django.conf import settings
from django.core.mail import send_mail

from apps.blogs.models import Comment


@shared_task(name="send_new_comment_email")
def send_new_comment_email(comment_id: int) -> str:
    """Send email to post author about new comment"""

    comment = Comment.objects.select_related("post", "author").get(id=comment_id)

    send_mail(
        subject=f'New comment on "{comment.post.title}"',
        message=f"Author first name: {comment.author.first_name}\nAuthor last name: {comment.author.last_name}\nComment: {comment.body}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[comment.post.author.id],
    )

    return f"New comment on post email sent to {comment.post.author}"

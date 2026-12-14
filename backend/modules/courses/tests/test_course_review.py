
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from modules.courses.models import (
    Category,
    Course,
    CourseVersion,
    CourseReview,
    CourseReviewIssue,
    CourseReviewResponse,
)


User = get_user_model()


class CourseReviewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            email="review-author@example.com",
            password="TestPassword123!",
        )
        cls.reviewer = User.objects.create_user(
            email="reviewer@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.author,
            category=cls.category,
            code="review-test-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.author,
        )

    def create_review(self, **kwargs):
        defaults = {
            "course": self.course,
            "version": self.version,
            "submitted_by": self.author,
            "submission_note": "Please review this course.",
        }
        defaults.update(kwargs)
        return CourseReview.objects.create(**defaults)

    def test_review_starts_as_pending(self):
        review = self.create_review()
        self.assertEqual(review.status, CourseReview.Status.PENDING)
        self.assertIsNone(review.reviewed_by)
        self.assertIsNone(review.reviewed_at)

    def test_review_can_be_approved(self):
        review = self.create_review()
        review.status = CourseReview.Status.APPROVED
        review.reviewed_by = self.reviewer
        review.reviewed_at = timezone.now()
        review.save()
        review.refresh_from_db()
        self.assertEqual(review.status, CourseReview.Status.APPROVED)

    def test_review_can_be_rejected(self):
        review = self.create_review()
        review.status = CourseReview.Status.REJECTED
        review.reviewed_by = self.reviewer
        review.reviewed_at = timezone.now()
        review.save()
        review.refresh_from_db()
        self.assertEqual(review.status, CourseReview.Status.REJECTED)

    def test_review_can_request_changes(self):
        review = self.create_review()
        review.status = CourseReview.Status.CHANGES_REQUESTED
        review.reviewed_by = self.reviewer
        review.reviewed_at = timezone.now()
        review.save()
        self.assertEqual(
            review.status,
            CourseReview.Status.CHANGES_REQUESTED,
        )

    def test_review_cannot_use_version_from_another_course(self):
        another_course = Course.objects.create(
            owner=self.author,
            category=self.category,
            code="another-review-course",
        )
        review = CourseReview(
            course=self.course,
            version=CourseVersion.objects.create(
                course=another_course,
                version_number=1,
                created_by=self.author,
            ),
            submitted_by=self.author,
        )
        with self.assertRaises(ValidationError):
            review.save()

    def test_reviewed_status_requires_reviewer(self):
        review = self.create_review()
        review.status = CourseReview.Status.APPROVED
        review.reviewed_at = timezone.now()
        with self.assertRaises(ValidationError):
            review.save()

    def test_reviewed_status_requires_reviewed_at(self):
        review = self.create_review()
        review.status = CourseReview.Status.APPROVED
        review.reviewed_by = self.reviewer
        with self.assertRaises(ValidationError):
            review.save()

    def test_submission_note_cannot_be_changed(self):
        review = self.create_review()
        review.submission_note = "Changed note."
        with self.assertRaises(ValidationError):
            review.save()

    def test_completed_review_cannot_be_modified(self):
        review = self.create_review()
        review.status = CourseReview.Status.APPROVED
        review.reviewed_by = self.reviewer
        review.reviewed_at = timezone.now()
        review.save()
        review.review_note = "Changed after completion."
        with self.assertRaises(ValidationError):
            review.save()

    def test_review_cannot_be_deleted(self):
        review = self.create_review()
        with self.assertRaises(ValidationError):
            review.delete()


class CourseReviewIssueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            email="issue-author@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.author,
            category=cls.category,
            code="issue-test-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.author,
        )
        cls.review = CourseReview.objects.create(
            course=cls.course,
            version=cls.version,
            submitted_by=cls.author,
        )

    def create_issue(self, **kwargs):
        defaults = {
            "review": self.review,
            "title": "Missing course material",
            "description": "The course needs additional material.",
        }
        defaults.update(kwargs)
        return CourseReviewIssue.objects.create(**defaults)

    def test_issue_default_values(self):
        issue = self.create_issue()
        self.assertEqual(issue.status, CourseReviewIssue.Status.OPEN)
        self.assertEqual(issue.severity, CourseReviewIssue.Severity.MEDIUM)
        self.assertIsNone(issue.resolved_at)

    def test_issue_can_be_created(self):
        issue = self.create_issue()
        self.assertEqual(issue.review, self.review)
        self.assertEqual(issue.title, "Missing course material")

    def test_empty_title_is_invalid(self):
        issue = CourseReviewIssue(
            review=self.review,
            title=" ",
            description="Description",
        )
        with self.assertRaises(ValidationError):
            issue.save()

    def test_empty_description_is_invalid(self):
        issue = CourseReviewIssue(
            review=self.review,
            title="Issue title",
            description="  ",
        )
        with self.assertRaises(ValidationError):
            issue.save()

    def test_issue_can_be_resolved(self):
        issue = self.create_issue()
        issue.status = CourseReviewIssue.Status.RESOLVED
        issue.resolution_note = "The missing material was added."
        issue.save()
        issue.refresh_from_db()
        self.assertEqual(issue.status, CourseReviewIssue.Status.RESOLVED)
        self.assertIsNotNone(issue.resolved_at)

    def test_issue_can_be_accepted(self):
        issue = self.create_issue()
        issue.status = CourseReviewIssue.Status.ACCEPTED
        issue.resolution_note = "The issue was accepted."
        issue.save()
        self.assertEqual(issue.status, CourseReviewIssue.Status.ACCEPTED)

    def test_resolution_requires_note(self):
        issue = self.create_issue()
        issue.status = CourseReviewIssue.Status.RESOLVED
        with self.assertRaises(ValidationError):
            issue.save()

    def test_open_issue_cannot_have_resolution_date(self):
        issue = self.create_issue()
        issue.resolved_at = timezone.now()
        with self.assertRaises(ValidationError):
            issue.save()

    def test_issue_title_cannot_be_changed(self):
        issue = self.create_issue()
        issue.title = "Changed title"
        with self.assertRaises(ValidationError):
            issue.save()

    def test_issue_description_cannot_be_changed(self):
        issue = self.create_issue()
        issue.description = "Changed description"
        with self.assertRaises(ValidationError):
            issue.save()

    def test_issue_severity_cannot_be_changed(self):
        issue = self.create_issue()
        issue.severity = CourseReviewIssue.Severity.HIGH
        with self.assertRaises(ValidationError):
            issue.save()

    def test_resolved_issue_cannot_be_modified(self):
        issue = self.create_issue()
        issue.status = CourseReviewIssue.Status.RESOLVED
        issue.resolution_note = "Resolved."
        issue.save()
        issue.resolution_note = "Changed."
        with self.assertRaises(ValidationError):
            issue.save()

    def test_issue_cannot_be_deleted(self):
        issue = self.create_issue()
        with self.assertRaises(ValidationError):
            issue.delete()

    def test_issue_cannot_be_created_after_review_completion(self):
        self.review.status = CourseReview.Status.APPROVED
        self.review.reviewed_by = self.author
        self.review.reviewed_at = timezone.now()
        self.review.save()

        with self.assertRaises(ValidationError):
            self.create_issue()


class CourseReviewResponseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            email="response-author@example.com",
            password="TestPassword123!",
        )
        cls.category = Category.objects.create()
        cls.course = Course.objects.create(
            owner=cls.author,
            category=cls.category,
            code="response-test-course",
        )
        cls.version = CourseVersion.objects.create(
            course=cls.course,
            version_number=1,
            created_by=cls.author,
        )
        cls.review = CourseReview.objects.create(
            course=cls.course,
            version=cls.version,
            submitted_by=cls.author,
        )
        cls.issue = CourseReviewIssue.objects.create(
            review=cls.review,
            title="Missing material",
            description="Additional material is required.",
        )

    def create_response(self, **kwargs):
        defaults = {
            "issue": self.issue,
            "responded_by": self.author,
            "response": "The requested material has been added.",
        }
        defaults.update(kwargs)
        return CourseReviewResponse.objects.create(**defaults)

    def test_response_can_be_created(self):
        response = self.create_response()
        self.assertEqual(response.issue, self.issue)
        self.assertEqual(response.responded_by, self.author)
        self.assertIsNotNone(response.created_at)

    def test_empty_response_without_attachment_is_invalid(self):
        response = CourseReviewResponse(
            issue=self.issue,
            responded_by=self.author,
            response=" ",
        )
        with self.assertRaises(ValidationError):
            response.save()

    def test_response_cannot_be_modified(self):
        response = self.create_response()
        response.response = "Changed response."
        with self.assertRaises(ValidationError):
            response.save()

    def test_response_cannot_be_deleted(self):
        response = self.create_response()
        with self.assertRaises(ValidationError):
            response.delete()

    def test_response_cannot_be_added_to_closed_issue(self):
        self.issue.status = CourseReviewIssue.Status.RESOLVED
        self.issue.resolution_note = "Resolved."
        self.issue.save()

        with self.assertRaises(ValidationError):
            self.create_response()

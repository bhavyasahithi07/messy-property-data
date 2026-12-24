import { useState } from "react";
import { getReviews, type ReviewQueue } from "../api/reviews";
import { useLoad } from "../useLoad";
import { useReviewerName } from "../useReviewerName";
import { counted, formatNumber } from "../words";
import { ErrorBox } from "./ErrorBox";
import { LoadingBox } from "./LoadingBox";
import { QuestionCard } from "./QuestionCard";
import { ReviewerName } from "./ReviewerName";

function describe({ total, reviews }: ReviewQueue): string {
  const open = `${counted(total, "open question", "open questions")}.`;
  if (total === reviews.length) return `${open} Price comes first.`;
  const verb = reviews.length === 1 ? "is" : "are";
  return `${open} The first ${formatNumber(reviews.length)} ${verb} shown, price first.`;
}

export function ReviewPage() {
  const { state, retry } = useLoad("reviews", getReviews);
  const [name, setName] = useReviewerName();
  const [notice, setNotice] = useState<string>();
  const [answeredIds, setAnsweredIds] = useState<number[]>([]);

  if (state.kind === "loading") {
    return <LoadingBox what="the open questions" />;
  }
  if (state.kind === "error") {
    return <ErrorBox error={state.error} onRetry={retry} />;
  }

  // The list still has a question for a moment after it is answered.
  const reviews = state.data.reviews.filter(
    (review) => !answeredIds.includes(review.id),
  );
  const answered = state.data.reviews.length - reviews.length;
  const queue = { total: state.data.total - answered, reviews };
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold">Questions for you</h2>
      {notice && (
        <p
          role="status"
          className="rounded border border-green-700 bg-green-50 p-3 text-green-900"
        >
          {notice}
        </p>
      )}
      {queue.total === 0 ? (
        <p>Nothing needs you right now.</p>
      ) : (
        <>
          <p>{describe(queue)}</p>
          <ReviewerName name={name} onSave={setName} />
          {queue.reviews.map((review) => (
            <QuestionCard
              key={review.id}
              review={review}
              name={name}
              onRefresh={retry}
              onAnswered={({ open_questions: left }) => {
                setAnsweredIds((ids) => [...ids, review.id]);
                setNotice(
                  `Saved. ${counted(left, "question", "questions")} left.`,
                );
                retry();
              }}
            />
          ))}
        </>
      )}
    </div>
  );
}

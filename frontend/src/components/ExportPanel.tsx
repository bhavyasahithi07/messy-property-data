import { useState } from "react";
import { getExport, type HouseList } from "../api/houses";
import { mainButton } from "../styles";
import { useSubmit } from "../useSubmit";
import { counted, formatNumber } from "../words";
import { ErrorBox } from "./ErrorBox";

const FILE_NAME = "clean-houses.csv";

function saveAs(content: Blob, name: string) {
  const url = URL.createObjectURL(content);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}

export function ExportPanel({ counts }: { counts: HouseList["export"] }) {
  const { state, submit } = useSubmit();
  const [isSaved, setIsSaved] = useState(false);

  function save() {
    setIsSaved(false);
    submit(async () => {
      saveAs(await getExport(), FILE_NAME);
      setIsSaved(true);
    });
  }

  return (
    <div className="space-y-2">
      <button
        type="button"
        disabled={counts.ready === 0 || state.kind === "saving"}
        onClick={save}
        className={mainButton}
      >
        Export {counted(counts.ready, "house", "houses")}
      </button>
      {counts.left_out > 0 && (
        <p className="text-slate-600">
          {`${formatNumber(counts.left_out)} left out, because they need review or were rejected.`}
        </p>
      )}
      {isSaved && <p role="status">Saved as {FILE_NAME}.</p>}
      {state.kind === "error" && (
        <ErrorBox error={state.error} onRetry={state.retry} />
      )}
    </div>
  );
}

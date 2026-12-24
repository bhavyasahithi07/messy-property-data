import { formatTime } from "../words";

export function ImportTime({ moment }: { moment: string }) {
  return <time dateTime={moment}>{formatTime(moment)}</time>;
}

"""PiAPI Kling image-to-video API client."""

import base64
import logging
import time
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image

from poster_animator.config import KlingConfig

logger = logging.getLogger(__name__)


class KlingAPIError(Exception):
    """Raised when the API returns an error."""

    def __init__(self, code: int, message: str):
        self.code = code
        super().__init__(f"API error {code}: {message}")


class KlingClient:
    """Client for Kling AI image-to-video via PiAPI.

    Handles file upload, task submission, polling, and result download.
    """

    ENDPOINT_CREATE_TASK = "/api/v1/task"
    ENDPOINT_GET_TASK = "/api/v1/task/{task_id}"
    ENDPOINT_EXTEND_VIDEO = "/api/kling/v1/video/{task_id}/extend"
    ENDPOINT_UPLOAD = "/api/ephemeral_resource"

    def __init__(self, config: KlingConfig):
        self.config = config
        self._session = requests.Session()

    def _headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "x-api-key": self.config.api_key,
        }

    def _handle_response(self, resp: requests.Response) -> dict:
        """Parse API response and raise on errors."""
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            raise KlingAPIError(code=resp.status_code, message=resp.text)

        if not resp.ok:
            error = data.get("error", {})
            msg = error.get("message", "") if isinstance(error, dict) else ""
            msg = msg or data.get("message", resp.text)
            raise KlingAPIError(
                code=data.get("code", resp.status_code),
                message=msg,
            )

        code = data.get("code", 0)
        if code != 200 and code != 0:
            raise KlingAPIError(
                code=code,
                message=data.get("message", "Unknown error"),
            )

        return data.get("data", {})

    def upload_image(self, image_path: str | Path) -> str:
        """Upload a local image and return a temporary public URL.

        PiAPI's Kling API requires a publicly accessible image URL.
        This uploads the image to PiAPI's ephemeral storage (24hr TTL).

        Unsupported formats (e.g., AVIF) are converted to JPEG before upload.

        Args:
            image_path: Path to the local image file.

        Returns:
            Public URL for the uploaded image.
        """
        path = Path(image_path)
        suffix = path.suffix.lower()

        # PiAPI upload supports: jpg, jpeg, png, webp
        supported = {".jpg", ".jpeg", ".png", ".webp"}

        if suffix in supported:
            raw = path.read_bytes()
            file_name = path.name
        else:
            # Convert to JPEG
            logger.info("Converting %s to JPEG for upload", suffix)
            buf = BytesIO()
            Image.open(path).convert("RGB").save(buf, format="JPEG", quality=95)
            raw = buf.getvalue()
            file_name = f"{path.stem}.jpg"

        b64 = base64.b64encode(raw).decode("utf-8")

        logger.info("Uploading image: %s (%.1f MB)", file_name, len(raw) / 1e6)

        resp = self._session.post(
            f"{self.config.upload_url}{self.ENDPOINT_UPLOAD}",
            json={
                "file_name": file_name,
                "file_data": b64,
            },
            headers=self._headers(),
            timeout=60,
        )
        data = self._handle_response(resp)
        url = data["url"]
        logger.info("Upload complete: %s", url)
        return url

    def submit_image_to_video(
        self,
        image_url: str,
        prompt: str = "",
        negative_prompt: str = "",
        version: str | None = None,
        mode: str | None = None,
        duration: int | None = None,
        cfg_scale: float | None = None,
    ) -> str:
        """Submit an image-to-video generation task.

        Args:
            image_url: Publicly accessible URL of the poster image.
            prompt: Motion/scene description for the animation.
            negative_prompt: Elements to avoid in the generation.
            version: Kling model version (default from config).
            mode: Quality mode - "std" or "pro" (default from config).
            duration: Video duration in seconds - 5 or 10 (default from config).
            cfg_scale: Prompt adherence strength 0-1 (default from config).

        Returns:
            task_id for polling the task status.
        """
        task_input = {
            "image_url": image_url,
            "prompt": prompt or "",
            "negative_prompt": negative_prompt or "",
            "cfg_scale": cfg_scale if cfg_scale is not None else self.config.cfg_scale,
            "mode": mode or self.config.mode,
            "duration": duration or self.config.duration,
            "version": version or self.config.version,
        }

        payload = {
            "model": "kling",
            "task_type": "video_generation",
            "input": task_input,
        }

        logger.info(
            "Submitting image-to-video task: version=%s, mode=%s, duration=%ds",
            task_input["version"],
            task_input["mode"],
            task_input["duration"],
        )
        logger.debug("Request payload: %s", {**payload, "input": {**task_input, "image_url": "[redacted]"}})

        resp = self._session.post(
            f"{self.config.base_url}{self.ENDPOINT_CREATE_TASK}",
            json=payload,
            headers=self._headers(),
            timeout=30,
        )
        data = self._handle_response(resp)
        task_id = data["task_id"]
        logger.info("Task submitted: task_id=%s", task_id)
        return task_id

    def submit_extend_video(
        self,
        origin_task_id: str,
        prompt: str = "",
    ) -> str:
        """Submit a video extension task to continue an existing video.

        Args:
            origin_task_id: Task ID of the completed video to extend.
            prompt: Motion description for the extended portion.

        Returns:
            task_id for polling the extension task status.
        """
        task_input = {"origin_task_id": origin_task_id}
        if prompt:
            task_input["prompt"] = prompt

        payload = {
            "model": "kling",
            "task_type": "extend_video",
            "input": task_input,
        }

        logger.info("Submitting extend_video task for origin=%s", origin_task_id)
        logger.debug("Extend payload: %s", payload)

        resp = self._session.post(
            f"{self.config.base_url}{self.ENDPOINT_CREATE_TASK}",
            json=payload,
            headers=self._headers(),
            timeout=30,
        )
        data = self._handle_response(resp)
        task_id = data["task_id"]
        logger.info("Extend task submitted: task_id=%s", task_id)
        return task_id

    def get_task_status(self, task_id: str) -> dict:
        """Query the status of a generation task.

        Args:
            task_id: The task ID returned from submit_image_to_video.

        Returns:
            Full task data dict with status, output, and error fields.
        """
        endpoint = self.ENDPOINT_GET_TASK.format(task_id=task_id)
        resp = self._session.get(
            f"{self.config.base_url}{endpoint}",
            headers=self._headers(),
            timeout=30,
        )
        return self._handle_response(resp)

    def wait_for_completion(self, task_id: str) -> dict:
        """Poll a task until it completes or times out.

        Args:
            task_id: The task ID to poll.

        Returns:
            Completed task data dict with video output.

        Raises:
            TimeoutError: If the task does not complete within the timeout.
            KlingAPIError: If the task fails.
        """
        deadline = time.time() + self.config.poll_timeout
        logger.info(
            "Polling task %s (interval=%ds, timeout=%ds)",
            task_id,
            self.config.poll_interval,
            self.config.poll_timeout,
        )

        while time.time() < deadline:
            data = self.get_task_status(task_id)
            status = data.get("status", "")

            status_lower = status.lower()
            if status_lower == "completed":
                logger.info("Task %s completed successfully", task_id)
                return data
            elif status_lower == "failed":
                error = data.get("error", {})
                msg = error.get("message", "Unknown failure") if isinstance(error, dict) else str(error)
                raise KlingAPIError(code=-1, message=f"Task failed: {msg}")

            logger.info("Task %s status: %s", task_id, status)
            time.sleep(self.config.poll_interval)

        raise TimeoutError(
            f"Task {task_id} did not complete within {self.config.poll_timeout}s"
        )

    @staticmethod
    def extract_video_url(task_data: dict) -> str:
        """Extract the video URL from completed task data.

        Handles both standard output formats:
          - task_data["output"]["video"]
          - task_data["output"]["works"][0]["video"]["resource"]

        Args:
            task_data: The completed task data dict.

        Returns:
            The video download URL.
        """
        output = task_data.get("output", {})

        # Try direct video URL first
        if output.get("video"):
            return output["video"]

        # Try works array format
        works = output.get("works", [])
        if works:
            video = works[0].get("video", {})
            # Prefer unwatermarked version
            url = video.get("resource_without_watermark") or video.get("resource", "")
            if url:
                return url

        raise KlingAPIError(code=-1, message=f"No video URL found in task output: {output}")

    def download_video(self, video_url: str, output_path: str | Path) -> Path:
        """Download a generated video to a local file.

        Args:
            video_url: The URL of the generated video.
            output_path: Local path to save the video file.

        Returns:
            Path to the downloaded file.
        """
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        logger.info("Downloading video to %s", output)
        resp = self._session.get(video_url, stream=True, timeout=120)
        resp.raise_for_status()

        with open(output, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)

        logger.info("Download complete: %s (%.1f MB)", output, output.stat().st_size / 1e6)
        return output

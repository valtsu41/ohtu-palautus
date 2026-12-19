"""Robot Framework keywords for exercising the web game over HTTP."""

import json
import sys
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from http.server import ThreadingHTTPServer
from web import Pelipalvelin


class WebGameLibrary:
    ROBOT_LIBRARY_SCOPE = "SUITE"

    def start_web_server(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Pelipalvelin)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def stop_web_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join()

    def get_page(self, path="/"):
        try:
            with urlopen(self.base_url + path) as response:
                return {"status": response.status, "body": response.read().decode("utf-8")}
        except HTTPError as error:
            return {"status": error.code, "body": error.read().decode("utf-8")}

    def post_json(self, path, payload):
        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urlopen(request) as response:
                return {"status": response.status, "body": json.loads(response.read())}
        except HTTPError as error:
            return {"status": error.code, "body": json.loads(error.read())}

    def create_game(self, mode):
        response = self.post_json("/api/new", {"mode": mode})
        if response["status"] != 200:
            raise AssertionError(f"Game creation failed: {response}")
        return response["body"]

    def play_round(self, game_id, player_move, opponent_move=None):
        payload = {"id": game_id, "move": player_move}
        if opponent_move is not None:
            payload["opponentMove"] = opponent_move
        return self.post_json("/api/move", payload)

from flask import Flask, send_file, request, jsonify
import getFullList
import getLinks

app = Flask(__name__)

#spin up html file
@app.route("/")
def home():
    print("serverRunning")
    return send_file("/Users/derekrissler/Desktop/sand/Automate/templates/frontend.html")

#have the getFullList file scrape and send back the full list of names
@app.route("/run-getFullList", methods=["POST"])
def run_getNames():
    result = getFullList.sendNamesToFrontEnd()
    return jsonify({"result": result})

#Send links to getLinks file
@app.route("/get-links", methods=["POST"])
def get_links():
    data = request.get_json()

    if not data or "names" not in data:
        return jsonify({"error": "No names provided"}), 400

    names = data["names"]
    links = getLinks.processLinks(names)

    return jsonify({"links": links})

   

if __name__ == "__main__":
    app.run(debug=True)

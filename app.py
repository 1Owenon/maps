import os
import json
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Replace with your actual Google Maps API key
GOOGLE_MAPS_API_KEY = "AIzaSyDRwC5YXE9ZFW6mypLUrV7-AFKzujBt1-A"

# The main route for the directions page
@app.route("/")
def index():
    return render_template("index.html")

# The route that handles the directions API call
@app.route("/get_directions", methods=["POST"])
def get_directions():
    data = request.json
    origin = data.get("origin")
    destination = data.get("destination")
    
    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400

    # Base URL for the Google Maps Directions API
    base_url = "https://maps.googleapis.com/maps/api/directions/json"
    
    # Parameters for the API request
    params = {
        "origin": origin,
        "destination": destination,
        "key": GOOGLE_MAPS_API_KEY
    }

    try:
        # Make the GET request to the Google Maps API
        response = requests.get(base_url, params=params)
        response.raise_for_status() # Raise an error for bad status codes
        
        directions_data = response.json()
        
        # Check if the API returned a valid route
        if directions_data["status"] == "OK" and directions_data["routes"]:
            # Extract the first route's steps
            steps = directions_data["routes"][0]["legs"][0]["steps"]
            formatted_directions = []
            for step in steps:
                # Get the instruction for each step and clean up the HTML tags
                instruction = step["html_instructions"].replace("<b>", "").replace("</b>", "")
                formatted_directions.append(instruction)
            
            return jsonify({"directions": formatted_directions})
        else:
            return jsonify({"error": directions_data.get("error_message", "No route found.")}), 404
            
    except requests.exceptions.RequestException as e:
        # Handle network or other request-related errors
        return jsonify({"error": f"API request failed: {e}"}), 500
    except Exception as e:
        # Handle any other exceptions
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500

if __name__ == "__main__":
    # Ensure the templates directory exists
    if not os.path.exists('templates'):
        os.makedirs('templates')
    app.run(debug=True)

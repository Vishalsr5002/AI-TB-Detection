import React, {useState} from "react";
import axios from "axios";

function Dashboard(){

  const API = "http://127.0.0.1:5000";

  const [file,setFile] = useState(null);
  const [name,setName] = useState("");
  const [age,setAge] = useState("");
  const [symptoms,setSymptoms] = useState([]);

  const [result,setResult] = useState(null);

  const handleSymptomChange = (symptom)=>{

    if(symptoms.includes(symptom)){
      setSymptoms(symptoms.filter(s=>s!==symptom));
    }else{
      setSymptoms([...symptoms,symptom]);
    }

  };

  const handleSubmit = async(e)=>{

    e.preventDefault();

    if(!file || !name || !age){
      alert("Please fill all fields");
      return;
    }

    const formData = new FormData();

    formData.append("file",file);
    formData.append("name",name);
    formData.append("age",age);

    symptoms.forEach(symptom=>{
      formData.append("symptoms",symptom);
    });

    try{

      const res = await axios.post(
        `${API}/predict`,
        formData,
        {
          headers:{
            "Content-Type":"multipart/form-data"
          }
        }
      );

      setResult(res.data);

    }catch(error){

      console.error("Prediction Error:",error);
      alert("Prediction failed");

    }

  };

  return(

    <div className="dashboard">

      <form onSubmit={handleSubmit}>

        <input
        type="file"
        onChange={(e)=>setFile(e.target.files[0])}
        />

        <input
        placeholder="Patient Name"
        value={name}
        onChange={(e)=>setName(e.target.value)}
        />

        <input
        placeholder="Age"
        value={age}
        onChange={(e)=>setAge(e.target.value)}
        />

        <div className="symptoms">

          <h3>Select Symptoms</h3>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("cough")}/>
            Persistent Cough
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("fever")}/>
            Fever
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("night_sweats")}/>
            Night Sweats
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("weight_loss")}/>
            Weight Loss
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("chest_pain")}/>
            Chest Pain
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("fatigue")}/>
            Fatigue
          </label>

          <label>
            <input type="checkbox" onChange={()=>handleSymptomChange("blood_cough")}/>
            Blood in Cough
          </label>

        </div>

        <button>
          Analyze
        </button>

      </form>

      {result &&(

        <div className="result">

          <h3>{result.result}</h3>

          <p>X-ray Probability: {result.xray_tb_probability}%</p>

          <p>Symptom Probability: {result.symptom_probability}%</p>

          <p>Final Probability: {result.final_tb_probability}%</p>

          <img
          src={`${API}${result.heatmap_url}`}
          width="300"
          alt="heatmap"
          />

          <br/>

          <a href={`${API}${result.report_url}`}>
            Download Report
          </a>

        </div>

      )}

    </div>

  );

}

export default Dashboard;

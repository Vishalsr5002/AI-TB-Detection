import React,{useEffect,useState} from "react";
import axios from "axios";

function PatientHistory(){

  const [patients,setPatients] = useState([]);

  const API = "http://127.0.0.1:5000";

  useEffect(()=>{

    axios.get(`${API}/patients`)
    .then(res=>{
      setPatients(res.data);
    });

  },[]);

  return(

    <div>

      <h2>Patient History</h2>

      <table>

        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Age</th>
            <th>Result</th>
            <th>Report</th>
          </tr>
        </thead>

        <tbody>

          {patients.map((p,i)=>(

            <tr key={i}>

              <td>{p.id}</td>  

              <td>{p.name}</td>

              <td>{p.age}</td>

              <td>{p.result}</td>

              <td>

                <a href={`${API}${p.report}`}>
                  Download
                </a>

              </td>
            </tr>
          ))}

        </tbody>

      </table>

    </div>

  );

}

export default PatientHistory;

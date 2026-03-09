import React, {useState} from "react";

function Login({setLoggedIn}){

  const [email,setEmail] = useState("");
  const [password,setPassword] = useState("");

  const handleLogin = (e)=>{

    e.preventDefault();

    if(
      email==="vishalrajasekaran123@gmail.com" &&
      password==="password"
    ){
      setLoggedIn(true);
    }else{
      alert("Invalid login credentials");
    }

  };

  return(

    <div className="login-page">

      <form className="login-card" onSubmit={handleLogin}>

        <h2>TB Detection System</h2>

        <input
        placeholder="Email"
        value={email}
        onChange={(e)=>setEmail(e.target.value)}
        />

        <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e)=>setPassword(e.target.value)}
        />

        <button>Login</button>

      </form>

    </div>

  );

}

export default Login;
